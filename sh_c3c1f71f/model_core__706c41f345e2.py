"""model_core — shared dataclasses and canonical serialization.

Canonical JSON (sorted keys, compact separators, ensure_ascii) is the single
serialization used by the tamper-evident ledger and every artifact, so hashes
are reproducible byte-for-byte.
"""
from __future__ import annotations

import dataclasses
import json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


def canonical(obj: Any) -> str:
    """Deterministic JSON used for hashing and cross-file consistency."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256_hex(text: str) -> str:
    import hashlib
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def as_dict(obj) -> Dict[str, Any]:
    if dataclasses.is_dataclass(obj):
        return dataclasses.asdict(obj)
    return dict(obj)


@dataclass
class SourceRecord:
    """Provenance for one input: where it came from and when it was fetched."""
    source_id: str          # key in the official-sources catalog
    url: str
    fetched_at_s: int       # epoch seconds
    trust: str              # official-league | official-weather | secondary-provider
    status: str             # ok | failed | fixture
    detail: str = ""

    def age_s(self, now_s: int) -> int:
        return max(0, now_s - self.fetched_at_s)


@dataclass
class TeamStats:
    team: str
    league: str
    off_rating: float       # points per 100 possessions (adjusted)
    def_rating: float       # points allowed per 100 possessions
    pace: float             # possessions per 48 minutes
    elo: float = 1500.0
    arena: str = ""


@dataclass
class GameResult:
    """One row per game in the official results feed (verified finals only)."""
    date: str               # YYYY-MM-DD
    league: str
    home: str
    away: str
    home_score: int
    away_score: int
    quarter_scores: List[List[int]] = field(default_factory=list)  # [q][home,away]
    source: Optional[SourceRecord] = None
    verified: bool = False

    @property
    def winner(self) -> str:
        return self.home if self.home_score > self.away_score else self.away

    @property
    def margin_home(self) -> int:
        return self.home_score - self.away_score


@dataclass
class SlateGame:
    """Upcoming game on today's board."""
    league: str
    home: str
    away: str
    start_s: int            # epoch seconds of scheduled tip
    event_ticker: str = ""
    home_ticker: str = ""   # Kalshi market ticker for HOME wins
    away_ticker: str = ""


@dataclass
class PlayerGame:
    """Player box row used for prop modelling (current + career blend)."""
    player: str
    team: str
    league: str
    date: str
    stat: str               # 'points' | 'rebounds' | 'assists' ...
    value: float
    minutes: float = 30.0
    career_avg: float = 0.0
    season_avg: float = 0.0
    career_sd: float = 0.0


@dataclass
class PropLine:
    """A player prop market line (from sweep or fixture)."""
    player: str
    team: str
    league: str
    stat: str
    line: float
    side: str              # 'over' | 'under'
    ticker: str = ""
    market_price_c: int = 0    # YES-leg price in cents for the side named
    bid_c: int = 0
    ask_c: int = 0


@dataclass
class InjuryStatus:
    player: str
    team: str
    status: str            # e.g. questionable / probable / out / gtd
    detail: str = ""
    report_ts_s: int = 0


@dataclass
class InjuryReport:
    report_ts_s: int
    source: Optional[SourceRecord] = None
    entries: List[InjuryStatus] = field(default_factory=list)

    def changes_vs(self, prior: "InjuryReport") -> List[Dict[str, str]]:
        """Diff consecutive reports -> status-change records."""
        old = {e.player: e.status for e in (prior.entries if prior else [])}
        out = []
        for e in self.entries:
            prev = old.get(e.player)
            if prev is not None and prev != e.status:
                out.append({"player": e.player, "team": e.team, "from": prev,
                            "to": e.status, "report_ts_s": str(self.report_ts_s)})
        return out


@dataclass
class EstimatorOutput:
    """One estimator's probability for one side of one event."""
    name: str              # 'power' (A) | 'market_anchored' (B)
    prob: float
    detail: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MarketSnapshot:
    """Price x time sample. Prices are USD cents per contract (YES leg)."""
    ticker: str
    t_s: int               # epoch seconds
    bid_c: int
    ask_c: int
    last_c: int
    yes_price_c: int       # mid or last used for the series

    def row(self) -> Dict[str, Any]:
        return {"ticker": self.ticker, "t_s": self.t_s, "t_iso": iso_utc(self.t_s),
                "price_usd": round(self.yes_price_c / 100.0, 4),
                "price_c": self.yes_price_c, "bid_c": self.bid_c, "ask_c": self.ask_c,
                "last_c": self.last_c}


def iso_utc(t_s: int) -> str:
    import datetime
    return datetime.datetime.fromtimestamp(int(t_s), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(ts: str) -> int:
    import datetime
    return int(datetime.datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(
        tzinfo=datetime.timezone.utc).timestamp())
