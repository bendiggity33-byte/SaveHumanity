# file-uid: 96b079c02691df89 (over content excluding this line; see FILE_IDENTIFIERS.json)
"""Build a pipeline-ready slate from fetched OFFICIAL inputs + Kalshi demo markets.

Inputs are already-fetched payloads (schedule, ratings, standings, injury rows,
player season stats, Kalshi public markets, historical finals rows). This module
is pure: no network, fully unit-testable. A game enters the slate only when
both teams have ratings; a market price is attached only on a positive match
(market text contains both teams) — unmatched games are skipped with reasons,
never priced by invention.

Provenance honesty: caller must only label the resulting slate OFFICIAL when
stats meta["complete"] is True (all three cuts fetched). Incomplete enrichment
is reported in meta and the pipeline falls back to labelled sample mode.
"""
from __future__ import annotations

import re


def _market_text(m: dict) -> str:
    parts = [str(m.get(k) or "") for k in
             ("ticker", "event_ticker", "subtitle", "yes_sub_title", "title", "category", "series_ticker")]
    return " ".join(parts).upper()


def _price_of(m: dict) -> float | None:
    for k in ("yes_bid_dollars", "last_price_dollars", "previous_price_dollars", "yes_ask_dollars"):
        v = m.get(k)
        if v is not None:
            try:
                return float(v)
            except (TypeError, ValueError):
                pass
    if m.get("yes_bid") is not None:  # legacy cents field if ever present
        try:
            return float(m["yes_bid"]) / 100.0
        except (TypeError, ValueError):
            pass
    return None


def _team_matches(text: str, code: str, name: str) -> bool:
    """A team matches market text if its tricode appears as a substring
    (Kalshi tickers concatenate codes, e.g. ...26DEC26BOSNYK), its full name
    appears, or its unique mascot (last word, e.g. CELTICS) appears."""
    if code and code.upper() in text:
        return True
    if name and name.upper() in text:
        return True
    if name and " " in name.strip():
        mascot = name.strip().split()[-1].upper()
        if len(mascot) >= 4 and mascot in text:
            return True
    return False


def match_market(home_code: str, away_code: str, home_name: str, away_name: str,
                 markets: list[dict]) -> dict | None:
    for m in markets:
        text = _market_text(m)
        if (_team_matches(text, home_code, home_name)
                and _team_matches(text, away_code, away_name)
                and _price_of(m) is not None):
            return m
    return None


def attach_prop_markets(games: list[dict], markets: list[dict]) -> dict:
    """Attach parsed Kalshi NBA prop listings to matching slate games (by team pair).

    Listings are UNPRICED: pricing needs per-player season/career stat inputs,
    which neither live path supplies yet (flagged limitation L17). They are
    carried for the organized daily props report (price USD + retrieval time)."""
    from . import sports_data
    parsed = [p for p in (sports_data.parse_prop_market(m) for m in markets) if p]
    parsed_tickers = {p["ticker"] for p in parsed}
    diag = {"markets_seen": len(markets), "parsed": len(parsed), "attached": 0, "unmatched": 0,
            "unparsed_sample": [str(m.get("ticker")) for m in markets if m.get("ticker") not in parsed_tickers][:10]}
    for g in games:
        g.setdefault("raw_prop_markets", [])
    by_pair = {}
    for g in games:
        lg = str(g.get("league", "NBA"))
        if lg not in ("NBA", "NFL"):
            continue
        ac, hc = (g.get("away") or {}).get("code"), (g.get("home") or {}).get("code")
        if ac and hc:
            by_pair[(lg, ac.upper(), hc.upper())] = g
            by_pair[(lg, hc.upper(), ac.upper())] = g
    for p in parsed:
        g = by_pair.get((p.get("league", "NBA"), p["away_code"], p["home_code"]))
        if g is None:
            diag["unmatched"] += 1
            continue
        g["raw_prop_markets"].append(p)
        diag["attached"] += 1
    return diag


def _minutes_share(player_minutes_by_name: dict, player: str) -> float:
    mins = player_minutes_by_name.get(player.lower())
    if mins:
        return min(0.42, max(0.03, float(mins) / 240.0))
    return 0.20  # flagged default; PDF alone does not carry minutes


def build_live_slate(*, schedule_payload: dict, ratings: dict, standings: dict | None = None,
                     injury_rows: list[dict] | None = None,
                     player_minutes_by_name: dict | None = None,
                     kalshi_markets: list[dict] | None = None,
                     historical_rows: list[dict] | None = None,
                     league: str = "NBA", max_games: int = 15) -> tuple[dict, dict]:
    standings = standings or {}
    injury_rows = injury_rows or []
    player_minutes_by_name = {k.lower(): v for k, v in (player_minutes_by_name or {}).items()}
    markets = kalshi_markets or []
    games, skipped = [], []
    try:
        game_dates = (schedule_payload.get("leagueSchedule") or {}).get("gameDates", [])
    except Exception:
        game_dates = []
    dates_by_team: dict[str, list[str]] = {}
    for gd0 in game_dates:
        d0 = str(gd0.get("gameDate") or "")[:10]
        for g0 in gd0.get("games", []):
            for side in ("homeTeam", "awayTeam"):
                code0 = (g0.get(side) or {}).get("teamTricode")
                if code0 and d0:
                    dates_by_team.setdefault(code0, []).append(d0)
    for gd in game_dates:
        for g in gd.get("games", []):
            if int(g.get("gameStatus") or 0) != 1:  # scheduled only
                continue
            home_raw, away_raw = g.get("homeTeam") or {}, g.get("awayTeam") or {}
            hc, ac = home_raw.get("teamTricode"), away_raw.get("teamTricode")
            hn, an = home_raw.get("teamName"), away_raw.get("teamName")
            if hc not in ratings or ac not in ratings:
                skipped.append({"game": f"{ac}@{hc}", "reason": "missing ratings for a team"})
                continue
            mkt = match_market(hc, ac, hn or hc, an or ac, markets)
            if mkt is None:
                skipped.append({"game": f"{ac}@{hc}", "reason": "no Kalshi demo market matched both teams"})
                continue
            price = _price_of(mkt)
            bid = mkt.get("yes_bid_dollars"); ask = mkt.get("yes_ask_dollars")
            spread = None
            try:
                if bid is not None and ask is not None:
                    spread = float(ask) - float(bid)
            except (TypeError, ValueError):
                spread = None
            vol = mkt.get("volume_fp") or mkt.get("volume") or 0

            def injuries_for(team_name, code):
                out = []
                for r in injury_rows:
                    team_ok = (r.get("team") and team_name and r["team"].lower() in team_name.lower()) \
                        or (r.get("team") and code and code.lower() in r["team"].lower())
                    if r.get("team") and not team_ok:
                        continue
                    if not r.get("team"):
                        continue  # unattributed rows cannot be assigned honestly
                    out.append({"player": r["player"], "status": r["status"],
                                "minutes_share": round(_minutes_share(player_minutes_by_name, r["player"]), 4),
                                "usage_share": 0.20})
                return out

            def team_block(code, name):
                rt = ratings[code]
                gp = (standings.get(code) or {}).get("games_played") or rt.get("games_played") or 0
                return {"name": name or code, "code": code, "off_rating": rt["off_rating"],
                        "def_rating": rt["def_rating"], "pace": rt["pace"], "games_played": int(gp),
                        "injuries": injuries_for(name or code, code),
                        "schedule_dates": sorted(set(dates_by_team.get(code, [])))}

            tip = str(g.get("gameDateTimeUTC") or gd.get("gameDate") or "")
            games.append({
                "event_key": f"{league}|{tip[:10]}|{ac}@{hc}",
                "league": league, "category": "sports",
                "market_ticker": mkt.get("ticker") or mkt.get("event_ticker"),
                "tip_iso": tip,
                "home": team_block(hc, hn), "away": team_block(ac, an),
                "market": {"home_price_usd": price, "spread_usd": spread,
                           "volume": float(vol or 0), "line_move_minutes_ago": None},
                "player_props": [],
                "raw_prop_markets": [],
            })
            if len(games) >= max_games:
                break
        if len(games) >= max_games:
            break
    slate = {"provenance_class": "OFFICIAL_FETCHED", "games": games,
             "historical_results": historical_rows or [], "weather_markets": [], "tracked_series": []}
    meta = {"games_built": len(games), "skipped": skipped[:50],
            "note": "schedule_dates left empty in live slate (rest computed downstream only when schedule history supplied); "
                    "player props require per-market parsing and are added only via matched Kalshi prop markets (not invented)."}
    return slate, meta
