# SH-UID:see sh8c4f2a9e1b7d6c/uid.py unique_id('sh8c4f2a9e1b7d6c/core.py')
"""Shared dataclasses and small numeric helpers (stdlib only)."""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import datetime, timezone


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def norm_pdf(x: float) -> float:
    return math.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)


def log_loss(p: float, outcome: int) -> float:
    p = min(max(p, 1e-9), 1 - 1e-9)
    return -(outcome * math.log(p) + (1 - outcome) * math.log(1 - p))


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


@dataclass
class PlayerInput:
    name: str
    team: str
    season_mean: float            # current-season mean of the prop stat
    season_sd: float
    career_mean: float            # career season mean (regression prior)
    minutes_per_game: float = 30.0
    replacement_mean: float = 0.0  # production of the player who absorbs minutes
    status: str = "active"         # active | questionable | doubtful | out
    last10: list[float] = field(default_factory=list)  # recent prop values
    line: float | None = None      # market prop line (e.g. 24.5 pts)
    market_price: float | None = None  # probability/price implied by market


@dataclass
class TeamInput:
    name: str
    rating: float                  # net-rating style team strength (pts/game)
    wins: int = 0
    losses: int = 0
    point_diff_per_game: float = 0.0
    home_wins: int = 0
    home_games: int = 0
    schedule: list[datetime] = field(default_factory=list)  # tip times W/L ordered
    arena: str = ""
    players: list[PlayerInput] = field(default_factory=list)


@dataclass
class MarketQuote:
    ticker: str                    # Kalshi ticker, e.g. KXNBGAME-26DEC25LALBOS-LAL
    category: str                  # sports | weather | crypto | politics | ...
    yes_price: float               # dollars, 0..1 (cents/100)
    yes_bid: float | None = None
    yes_ask: float | None = None
    close_time: datetime | None = None
    event_ticker: str = ""
    total_line: float | None = None        # full-game totals line (points)
    total_over_price: float | None = None  # market price for OVER the total
    spread_line: float | None = None       # home margin line (neg = home favoured)
    spread_price: float | None = None      # market price for home covering""
    # provenance
    source: str = "sample"         # official | exchange | sample
    source_url: str = ""
    retrieved_at: datetime | None = None


@dataclass
class GameInput:
    league: str                    # NBA | NFL | NCAAF | NCAAMB | NCAAWB
    game_id: str
    home: TeamInput
    away: TeamInput
    tip_time: datetime
    # data provenance / freshness (gates 1-2 read these)
    source: str = "sample"
    source_url: str = ""
    retrieved_at: datetime | None = None
    data_retrieved_at: datetime | None = None
    injury_revision_at: datetime | None = None
    market: MarketQuote | None = None


@dataclass
class EstimatorResult:
    name: str                      # 'A_team_rating' | 'B_player_minutes'
    p_home_win: float
    margin_mean: float             # expected home margin (pts)
    detail: dict = field(default_factory=dict)
