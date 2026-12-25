"""Data models (plain dataclasses + dicts; every record carries provenance)."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class TeamRatings:
    """One team's season inputs recut from the three official stat pages.

    traditional: pace, offensive/defensive rating (per 100 possessions)
    opponent:    opponent shooting/efficiency allowed (used by Estimator B)
    advanced:    net rating & four factors (used for luck / shrinkage)
    All values are whatever the collector actually retrieved; None = missing
    and downstream gates fail closed on missing required fields.
    """
    team: str
    league: str = "NBA"
    games_played: int = 0
    pace: float | None = None            # possessions per 48 min (NBA scale)
    off_rating: float | None = None      # pts scored per 100 poss
    def_rating: float | None = None      # pts allowed per 100 poss
    net_rating: float | None = None
    opp_fg_pct: float | None = None      # opponent FG% (opponent page)
    opp_pts_per_game: float | None = None
    win_pct: float | None = None
    point_diff_per_game: float | None = None
    # calendar / context, filled from the official schedule
    rest_days: int | None = None
    back_to_back: bool | None = None
    games_last_4_days: int | None = None
    travel_km_last_7d: float | None = None   # needs sourced arena coords
    provenance: dict = field(default_factory=dict)  # source_url, retrieved_at, sha256


@dataclass
class GameInfo:
    game_id: str
    league: str
    home_team: str
    away_team: str
    tip_iso: str                       # UTC ISO-8601
    provenance: dict = field(default_factory=dict)


@dataclass
class PlayerLog:
    """Recent game log for one player (last N games, oldest -> newest)."""
    player: str
    team: str
    league: str
    points: list[float] = field(default_factory=list)     # per-game points
    minutes: list[float] = field(default_factory=list)
    provenance: dict = field(default_factory=dict)


@dataclass
class InjuryEntry:
    player: str
    team: str
    status: str                        # Out / Questionable / Doubtful / Probable / Available
    reason: str = ""


@dataclass
class InjurySnapshot:
    game_date: str
    revision_iso: str                  # report time, from official PDF filename/page
    retrieved_iso: str                 # when we downloaded it
    source_url: str
    sha256: str
    entries: list[InjuryEntry] = field(default_factory=list)
    text_extracted: bool = False


@dataclass
class MarketQuote:
    ticker: str
    event_ticker: str = ""
    title: str = ""
    category: str = ""                 # Kalshi category as returned (e.g. Sports/Weather)
    series_ticker: str = ""
    yes_bid: float | None = None       # dollars 0..1
    yes_ask: float | None = None
    last_price: float | None = None
    result: str | None = None          # 'yes'/'no' once resolved (capitalisation varies)
    status: str = ""                   # active/closed/settled as returned
    expires_iso: str | None = None
    retrieved_iso: str = ""
    rules_primary: str = ""            # settlement rule text as returned (gate G10 evidence)
    subtitle: str = ""                 # yes_sub_title as returned (strike/bracket text)
    provenance: dict = field(default_factory=dict)

    @property
    def mid(self) -> float | None:
        if self.yes_bid is not None and self.yes_ask is not None:
            return (self.yes_bid + self.yes_ask) / 2.0
        return self.last_price


@dataclass
class FinalResult:
    """One row per game in the official per-game result feed."""
    game_id: str
    league: str
    date_iso: str
    home_team: str
    away_team: str
    home_score: int
    away_score: int
    home_periods: list[int] = field(default_factory=list)   # quarter scores
    away_periods: list[int] = field(default_factory=list)
    verified: bool = False             # True only after official-final check
    provenance: dict = field(default_factory=dict)


@dataclass
class Candidate:
    """One tradable hypothesis for one event, before gates."""
    candidate_id: str
    strategy_id: str
    league: str
    event_kind: str                    # 'game' | 'player_prop' | 'parlay' | 'weather' | 'market'
    description: str
    ticker: str | None = None          # Kalshi market ticker if mapped
    side: str = "yes"                  # outcome we would be long: 'yes'/'no'
    game: GameInfo | None = None
    home: TeamRatings | None = None
    away: TeamRatings | None = None
    player: PlayerLog | None = None
    prop_line: float | None = None
    prop_market_yes: float | None = None   # de-vigged market prob for the prop
    market_yes_price: float | None = None  # executable ask (yes) dollars
    market_no_price: float | None = None   # executable ask (no) dollars
    injuries: dict[str, list[InjuryEntry]] = field(default_factory=dict)
    injuries_meta: dict = field(default_factory=dict)  # revision/retrieval times
    context: dict = field(default_factory=dict)        # strategy-specific extras
