"""Data collectors: parse verified cached sources into structured records.

Each collector reads from the on-disk cache (seeded by ``tools/seed_cache.py``)
so the pipeline is deterministic and reproducible. Provenance for every record
is attached from :mod:`src.sources`.
"""

from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass, field, asdict
from typing import Any

from src.fetch_transport import Fetcher, parse_tables, clean
from src.sources import SOURCES, provenance_block

LOG = logging.getLogger("collectors")


def _num(s: str, default: float = 0.0) -> float:
    s = clean(s).replace(",", "").strip()
    if not s or s in {"—", "-", "*"}:
        return default
    try:
        return float(s)
    except ValueError:
        return default


def _team_from_cell(cell: str) -> str:
    """Team display name without playoff/seed markers.

    Standings pages add seed markers such as ``Boston Celtics(1)`` (2026-27 page)
    or ``*`` / ``+`` (older pages). Both are stripped so the name matches the
    schedule and snapshot keys.
    """
    name = clean(cell).replace("*", "").replace("+", "")
    return re.sub(r"\s*\(\d+\)$", "", name).strip()


# --------------------------------------------------------------------------
# NBA standings
# --------------------------------------------------------------------------
@dataclass
class NBATeam:
    team: str
    conf: str
    wins: int
    losses: int
    ps_g: float
    pa_g: float
    srs: float
    source: str = "nba_standings"

    @property
    def point_diff(self) -> float:
        return round(self.ps_g - self.pa_g, 2)


def collect_nba_standings(fetcher: Fetcher) -> list[NBATeam]:
    text = fetcher.get(SOURCES["nba_standings"].url)
    out: list[NBATeam] = []
    for table in parse_tables(text):
        if not table or "PS/G" not in table[0]:
            continue
        header = clean(table[0][0])
        conf = "East" if "Eastern" in header else ("West" if "Western" in header else "Unknown")
        for row in table[1:]:
            cells = [clean(c) for c in row]
            if not cells or not cells[0]:
                continue
            team = _team_from_cell(cells[0])
            if team.lower() in {"western conference", "eastern conference"}:
                continue
            try:
                out.append(
                    NBATeam(
                        team=team,
                        conf=conf,
                        wins=int(_num(cells[1])),
                        losses=int(_num(cells[2])),
                        ps_g=_num(cells[5]),
                        pa_g=_num(cells[6]),
                        srs=_num(cells[7]),
                    )
                )
            except (IndexError, ValueError):
                continue
    # de-duplicate (division tables repeat conference rows)
    seen: dict[str, NBATeam] = {}
    for t in out:
        seen[t.team] = t
    return list(seen.values())


# --------------------------------------------------------------------------
# NBA per-game player stats
# --------------------------------------------------------------------------
@dataclass
class NBAPlayer:
    player: str
    team: str
    pos: str
    games: int
    minutes: float
    pts: float
    fg: float
    fga: float
    fg_pct: float
    three_p: float
    three_pa: float
    three_pct: float
    orb: float
    drb: float
    trb: float
    ast: float
    stl: float
    blk: float
    tov: float
    source: str = "nba_per_game"


def collect_nba_players(fetcher: Fetcher) -> list[NBAPlayer]:
    text = fetcher.get(SOURCES["nba_per_game"].url)
    out: list[NBAPlayer] = []
    for table in parse_tables(text):
        if not table or "PTS" not in table[0]:
            continue
        for row in table[1:]:
            cells = [clean(c) for c in row]
            if len(cells) < 30 or not cells[1]:
                continue
            try:
                out.append(
                    NBAPlayer(
                        player=cells[1],
                        team=cells[3],
                        pos=cells[4],
                        games=int(_num(cells[5])),
                        minutes=_num(cells[7]),
                        pts=_num(cells[28]),
                        fg=_num(cells[8]),
                        fga=_num(cells[9]),
                        fg_pct=_num(cells[10]),
                        three_p=_num(cells[11]),
                        three_pa=_num(cells[12]),
                        three_pct=_num(cells[13]),
                        orb=_num(cells[19]),
                        drb=_num(cells[20]),
                        trb=_num(cells[21]),
                        ast=_num(cells[22]),
                        stl=_num(cells[23]),
                        blk=_num(cells[24]),
                        tov=_num(cells[25]),
                    )
                )
            except (IndexError, ValueError):
                continue
    return out


# --------------------------------------------------------------------------
# NFL standings
# --------------------------------------------------------------------------
@dataclass
class NFLTeam:
    team: str
    wins: int
    losses: int
    pf: float
    pa: float
    pd: float
    srs: float
    source: str = "nfl_standings"

    @property
    def point_diff(self) -> float:
        return round(self.pf - self.pa, 2)


def collect_nfl_standings(fetcher: Fetcher) -> list[NFLTeam]:
    text = fetcher.get(SOURCES["nfl_standings"].url)
    out: list[NFLTeam] = []
    for table in parse_tables(text):
        if not table or "PF" not in table[0]:
            continue
        for row in table[1:]:
            cells = [clean(c) for c in row]
            if not cells or not cells[0]:
                continue
            team = _team_from_cell(cells[0])
            if team.lower() in {"afc", "nfc"} or team.endswith("East") or team.endswith("North") \
               or team.endswith("South") or team.endswith("West"):
                continue
            try:
                out.append(
                    NFLTeam(
                        team=team,
                        wins=int(_num(cells[1])),
                        losses=int(_num(cells[2])),
                        pf=_num(cells[5]),
                        pa=_num(cells[6]),
                        pd=_num(cells[7]),
                        srs=_num(cells[9]),
                    )
                )
            except (IndexError, ValueError):
                continue
    seen: dict[str, NFLTeam] = {}
    for t in out:
        seen[t.team] = t
    return list(seen.values())


# --------------------------------------------------------------------------
# Schedules (NCAA football / basketball)
# --------------------------------------------------------------------------
@dataclass
class GameResult:
    date: str
    home: str
    away: str
    home_pts: int | None
    away_pts: int | None
    neutral: bool
    venue: str
    source: str = ""

    @property
    def resolved(self) -> bool:
        return self.home_pts is not None and self.away_pts is not None

    @property
    def winner(self) -> str | None:
        if not self.resolved:
            return None
        if self.home_pts > self.away_pts:
            return self.home
        return self.away


def _parse_cfb_schedule(text: str, source: str) -> list[GameResult]:
    out: list[GameResult] = []
    for table in parse_tables(text):
        if not table or "Opponent" not in table[0]:
            continue
        for row in table[1:]:
            cells = [clean(c) for c in row]
            if len(cells) < 11 or not cells[4]:
                continue
            school = cells[4].replace("(", "").replace(")", "").strip()
            opp = cells[6].replace("(", "").replace(")", "").strip()
            neutral = "N" in cells[7]
            venue = ""
            try:
                home_pts = int(_num(cells[9])) if cells[9].strip() else None
                away_pts = int(_num(cells[10])) if cells[10].strip() else None
            except (ValueError, IndexError):
                home_pts = away_pts = None
            out.append(
                GameResult(
                    date=cells[1], home=school, away=opp,
                    home_pts=home_pts, away_pts=away_pts,
                    neutral=neutral, venue=venue, source=source,
                )
            )
    return out


def _parse_cbb_schedule(text: str, source: str) -> list[GameResult]:
    """Parse a Sports-Reference men's/women's schedule table.

    Column layout (verified against the 2026-27 Kansas page, 2026-12-25):
      0 G | 1 Date | 2 Time | 3 Type | 4 loc ('' home, '@' away, 'N' neutral)
      5 Opponent | 6 Conf | 7 SRS | 8 W/L | 9 Tm (Kansas pts) | 10 Opp pts
      11 OT | 12 W | 13 L | 14 Streak | 15 Arena
    ``Tm``/``Opp`` are from the school's perspective, so the home/away assignment
    depends on the ``loc`` column.
    """
    out: list[GameResult] = []
    for table in parse_tables(text):
        if not table or "Opponent" not in table[0]:
            continue
        for row in table[1:]:
            cells = [clean(c) for c in row]
            if len(cells) < 16 or not cells[5]:
                continue
            opp = cells[5].replace("(", "").replace(")", "").strip()
            opp = re.sub(r"\d+$", "", opp).strip()  # drop AP rank suffix, e.g. "Kentucky24"
            loc = cells[4].strip()
            neutral = loc == "N"
            venue = cells[15]
            try:
                tm = int(_num(cells[9])) if cells[9].strip() else None
                op = int(_num(cells[10])) if cells[10].strip() else None
            except (ValueError, IndexError):
                tm = op = None
            if loc == "@":
                home, away, home_pts, away_pts = opp, "Kansas", op, tm
            else:
                home, away, home_pts, away_pts = "Kansas", opp, tm, op
            out.append(
                GameResult(
                    date=cells[1], home=home, away=away,
                    home_pts=home_pts, away_pts=away_pts,
                    neutral=neutral, venue=venue, source=source,
                )
            )
    return out


def collect_cfb_schedule(fetcher: Fetcher) -> list[GameResult]:
    return _parse_cfb_schedule(fetcher.get(SOURCES["cfb_georgia_schedule"].url), "cfb_georgia_schedule")


def collect_cbb_schedule(fetcher: Fetcher) -> list[GameResult]:
    return _parse_cbb_schedule(fetcher.get(SOURCES["cbb_kansas_schedule"].url), "cbb_kansas_schedule")


# --------------------------------------------------------------------------
# Kalshi markets
# --------------------------------------------------------------------------
@dataclass
class KalshiMarket:
    event_ticker: str
    event_title: str
    event_category: str
    series_ticker: str
    ticker: str
    title: str
    market_type: str
    yes_bid: float
    yes_ask: float
    last_price: float
    close_time: str
    volume: float
    open_interest: float
    result: str
    rules: str
    source: str = "kalshi_events"

    @property
    def mid(self) -> float:
        if self.yes_bid and self.yes_ask:
            return round((self.yes_bid + self.yes_ask) / 2.0, 4)
        return round(self.last_price, 4)

    @property
    def spread(self) -> float:
        return round(self.yes_ask - self.yes_bid, 4)


def collect_kalshi_events(fetcher: Fetcher) -> list[KalshiMarket]:
    text = fetcher.get(SOURCES["kalshi_events"].url)
    # strip the markdown code fence the fetch tool wraps JSON in
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.DOTALL)
    raw = m.group(1) if m else text
    data = json.loads(raw)
    out: list[KalshiMarket] = []
    for ev in data.get("events", []):
        for mk in ev.get("markets", []):
            out.append(
                KalshiMarket(
                    event_ticker=ev["event_ticker"],
                    event_title=ev.get("title", ""),
                    event_category=ev.get("category", ""),
                    series_ticker=ev.get("series_ticker", ""),
                    ticker=mk["ticker"],
                    title=mk.get("title", ""),
                    market_type=mk.get("market_type", ""),
                    yes_bid=_num(mk.get("yes_bid_dollars", "0")),
                    yes_ask=_num(mk.get("yes_ask_dollars", "1")),
                    last_price=_num(mk.get("last_price_dollars", "0")),
                    close_time=mk.get("close_time", ""),
                    volume=_num(mk.get("volume_fp", "0")),
                    open_interest=_num(mk.get("open_interest_fp", "0")),
                    result=mk.get("result", ""),
                    rules=mk.get("rules_primary", ""),
                )
            )
    return out


def collect_all(fetcher: Fetcher | None = None) -> dict[str, Any]:
    fetcher = fetcher or Fetcher(use_cache=True)
    return {
        "provenance": provenance_block(list(SOURCES)),
        "nba_teams": [asdict(t) for t in collect_nba_standings(fetcher)],
        "nba_players": [asdict(p) for p in collect_nba_players(fetcher)],
        "nfl_teams": [asdict(t) for t in collect_nfl_standings(fetcher)],
        "cfb_games": [asdict(g) for g in collect_cfb_schedule(fetcher)],
        "cbb_games": [asdict(g) for g in collect_cbb_schedule(fetcher)],
        "kalshi_markets": [asdict(m) for m in collect_kalshi_events(fetcher)],
    }


if __name__ == "__main__":
    data = collect_all()
    for k, v in data.items():
        if k != "provenance":
            print(f"{k}: {len(v)} records")
    print("NBA teams sample:", data["nba_teams"][0] if data["nba_teams"] else None)
    print("Kalshi markets sample:", data["kalshi_markets"][0] if data["kalshi_markets"] else None)
