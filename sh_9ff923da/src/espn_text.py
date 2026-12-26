"""Parser for ESPN NBA scoreboard pages captured as markdown text.

Input format: the markdown produced by converting
    https://www.espn.com/nba/scoreboard/_/date/{YYYYMMDD}
to text (the capture tool's HTML->markdown conversion). The repeating game
block layout is:

    Final                <- status line ("Final", "Final/OT", ...)
    1                    <- period label lines
    2
    3
    4
    OT                   <- only for overtime games
    T                    <- total label
    - [![(logo)](logo-url)](team-url)
    [Team Name](https://www.espn.com/nba/team/_/name/{slug}/...)
    (12-175-9Away)       <- record line, ends with Away or Home
    21                   <- quarter lines
    ...
    102                  <- final total line
    ...                  (second team block, same layout)

The date is taken from the "### {Weekday}, {Month} {D}, {YYYY}" section header.
Team identity is taken from the team-link URL slug (stable), not the display
name. home/away orientation is taken from the record line suffix.
"""

import re
from typing import List, Optional

from canonical import Game, canonical_from_espn_slug

_TEAM_LINK_RE = re.compile(
    r"^\[(?P<name>[^\]]+)\]\(https://www\.espn\.com/nba/team/_/name/(?P<slug>[a-z0-9]+)/"
)
_RECORD_RE = re.compile(r"^\((?P<rec>[0-9-]+)(?P<ha>Away|Home)\)$")
_DATE_HEADER_RE = re.compile(r"^###\s+(?P<weekday>\w+),\s+(?P<month>\w+)\s+(?P<day>\d{1,2}),\s+(?P<year>\d{4})$")

_MONTHS = {
    "January": 1, "February": 2, "March": 3, "April": 4, "May": 5, "June": 6,
    "July": 7, "August": 8, "September": 9, "October": 10, "November": 11,
    "December": 12,
}


def _is_int(line: str) -> bool:
    return bool(line) and line.isdigit()


def _is_status(line: str) -> bool:
    return line == "Final" or line.startswith("Final/")


def parse_espn_scoreboard_text(text: str, source: str = "espn-html-text") -> List[Game]:
    """Parse captured ESPN scoreboard markdown into Game records.

    Raises ValueError on structural surprises (strict parser: silent partial
    parses would undermine the agreement study).
    """
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    games: List[Game] = []
    date: Optional[str] = None

    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        m = _DATE_HEADER_RE.match(line)
        if m:
            date = "%04d-%02d-%02d" % (int(m.group("year")),
                                       _MONTHS[m.group("month")],
                                       int(m.group("day")))
            i += 1
            continue
        if _is_status(line):
            status = line
            if date is None:
                raise ValueError("game block before any date header")
            i += 1
            # Period label lines: integers, optional "OT" labels, then "T".
            # An "OT" label counts as a period (Final/OT games carry one
            # quarter value per label plus the OT period).
            n_periods = 0
            while i < n and (lines[i] in ("T", "OT") or _is_int(lines[i])):
                if lines[i] == "OT" or _is_int(lines[i]):
                    n_periods += 1
                i += 1
            # Two team blocks.
            teams = []
            for _ in range(2):
                # Logo line (starts with "- [![")
                while i < n and not lines[i].startswith("- [!["):
                    if _is_status(lines[i]) or _DATE_HEADER_RE.match(lines[i]):
                        raise ValueError("missing team block after status line")
                    i += 1
                if i >= n:
                    raise ValueError("truncated team block")
                i += 1
                # Team link line.
                if i >= n:
                    raise ValueError("truncated team block: no team link")
                tm = _TEAM_LINK_RE.match(lines[i])
                if not tm:
                    raise ValueError("unexpected team link line: %r" % lines[i][:80])
                slug = tm.group("slug")
                i += 1
                # Record line.
                if i >= n:
                    raise ValueError("truncated team block: no record line")
                rm = _RECORD_RE.match(lines[i])
                if not rm:
                    raise ValueError("unexpected record line: %r" % lines[i][:80])
                home_away = rm.group("ha")
                i += 1
                # Quarter/total number run.
                nums = []
                while i < n and _is_int(lines[i]):
                    nums.append(int(lines[i]))
                    i += 1
                if len(nums) < 2:
                    raise ValueError("no quarter/total numbers for team %r" % slug)
                quarters, total = nums[:-1], nums[-1]
                if len(quarters) != n_periods:
                    raise ValueError(
                        "period count mismatch: %d labels vs %d quarter values (%s)"
                        % (n_periods, len(quarters), slug))
                teams.append({
                    "slug": slug, "home_away": home_away,
                    "quarters": quarters, "pts": total,
                })
            away = next((t for t in teams if t["home_away"] == "Away"), None)
            home = next((t for t in teams if t["home_away"] == "Home"), None)
            if away is None or home is None:
                raise ValueError("game block missing away or home team")
            games.append(Game(
                date=date,
                away=canonical_from_espn_slug(away["slug"]),
                away_pts=away["pts"],
                away_quarters=list(away["quarters"]),
                home=canonical_from_espn_slug(home["slug"]),
                home_pts=home["pts"],
                home_quarters=list(home["quarters"]),
                status=status,
                source=source,
            ))
            continue
        i += 1
    return games
