"""Team-name canonicalization for the sh_9ff923da Tier-B evidence pack.

All sources are canonicalized to Basketball-Reference team codes (BRK, CHO, PHO,
WAS, UTA, ...) so ESPN and BR game records can be matched exactly.

Source-specific keys handled:
  * ESPN HTML scoreboard markdown: the team-link URL slug (bkn, wsh, gs, no, ...)
  * ESPN site.api JSON: the competitors[].team.abbreviation field (BKN, WSH, GS, ...)
  * Basketball-Reference day pages: the /teams/{CODE}/ URL code (already canonical)
"""

from dataclasses import dataclass, field
from typing import List, Optional

# The 30 canonical (Basketball-Reference style) NBA team codes.
CANONICAL = {
    "ATL", "BOS", "BRK", "CHI", "CHO", "CLE", "DAL", "DEN", "DET", "GSW",
    "HOU", "IND", "LAC", "LAL", "MEM", "MIA", "MIL", "MIN", "NOP", "NYK",
    "OKC", "ORL", "PHI", "PHO", "POR", "SAC", "SAS", "TOR", "UTA", "WAS",
}

# ESPN HTML scoreboard URL slug -> canonical code.
ESPN_SLUG_TO_CANONICAL = {
    "atl": "ATL", "bos": "BOS", "bkn": "BRK", "cha": "CHO", "chi": "CHI",
    "cle": "CLE", "dal": "DAL", "den": "DEN", "det": "DET", "gs": "GSW",
    "hou": "HOU", "ind": "IND", "lac": "LAC", "lal": "LAL", "mem": "MEM",
    "mia": "MIA", "mil": "MIL", "min": "MIN", "no": "NOP", "ny": "NYK",
    "okc": "OKC", "orl": "ORL", "phi": "PHI", "phx": "PHO", "por": "POR",
    "sac": "SAC", "sa": "SAS", "tor": "TOR", "utah": "UTA", "wsh": "WAS",
}

# ESPN site.api JSON team.abbreviation -> canonical code.
ESPN_ABBREV_TO_CANONICAL = {k.upper(): v for k, v in ESPN_SLUG_TO_CANONICAL.items()}

# A few ESPN JSON variants seen historically, kept for robustness.
ESPN_ABBREV_TO_CANONICAL.update({"UTA": "UTA", "WSH": "WAS", "PHX": "PHO"})


def canonical_from_espn_slug(slug: str) -> str:
    code = ESPN_SLUG_TO_CANONICAL.get(slug.strip().lower())
    if code is None:
        raise ValueError("unknown ESPN team slug: %r" % slug)
    return code


def canonical_from_espn_abbrev(abbrev: str) -> str:
    code = ESPN_ABBREV_TO_CANONICAL.get(abbrev.strip().upper())
    if code is None:
        raise ValueError("unknown ESPN team abbreviation: %r" % abbrev)
    return code


def canonical_from_br_code(code: str) -> str:
    c = code.strip().upper()
    if c not in CANONICAL:
        raise ValueError("unknown Basketball-Reference team code: %r" % code)
    return c


@dataclass
class Game:
    """One completed NBA game as recorded by a single source."""

    date: str                      # "YYYY-MM-DD"
    away: str                      # canonical team code
    away_pts: int
    home: str                      # canonical team code
    home_pts: int
    status: str = "Final"          # e.g. "Final" or "Final/OT"
    away_quarters: Optional[List[int]] = None
    home_quarters: Optional[List[int]] = None
    source: str = ""

    def key(self):
        return (self.date, self.away, self.home)

    def winner(self) -> Optional[str]:
        if self.away_pts > self.home_pts:
            return self.away
        if self.home_pts > self.away_pts:
            return self.home
        return None

    def quarter_sum_ok(self) -> Optional[bool]:
        """None when quarters are absent; else sum(quarters) == final."""
        checks = []
        for quarters, pts in ((self.away_quarters, self.away_pts),
                              (self.home_quarters, self.home_pts)):
            if quarters is None:
                return None
            checks.append(sum(quarters) == pts)
        return all(checks)

    def to_dict(self) -> dict:
        return {
            "date": self.date, "away": self.away, "away_pts": self.away_pts,
            "home": self.home, "home_pts": self.home_pts, "status": self.status,
            "away_quarters": self.away_quarters, "home_quarters": self.home_quarters,
            "source": self.source,
        }
