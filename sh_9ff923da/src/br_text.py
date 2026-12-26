"""Parser for Basketball-Reference daily box-score index pages captured as markdown.

Input format: the markdown produced by converting
    https://www.basketball-reference.com/boxscores/?month={M}&day={D}&year={YYYY}
to text. Each game appears as a finals table followed by a quarter-linescore
table (captured verbatim in sh_9ff923da/data/fixtures/br-day-20261222.md):

    |     |     |     |
    | --- | --- | --- |
    | [Dallas](https://www.basketball-reference.com/teams/DAL/2027.html) | 128 | [Final](https://www.basketball-reference.com/boxscores/202612220GSW.html) |
    | [Golden State](https://www.basketball-reference.com/teams/GSW/2027.html) | 118 |  |

    |  | 1 | 2 | 3 | 4 |
    | --- | --- | --- | --- | --- | --- |
    | [Dallas](https://www.basketball-reference.com/teams/DAL/2027.html) | 34 | 32 | 37 | 25 |
    | [Golden State](https://www.basketball-reference.com/teams/GSW/2027.html) | 32 | 26 | 32 | 28 |

Team identity comes from the /teams/{CODE}/ URL (already canonical). The
box-score link encodes the game date and home team (202612220GSW) and is used
as a cross-check. The page title/date header pins the date. Finals rows have
exactly two remaining cells (points + optional Final link), which excludes the
standings tables further down the page (seven cells); quarter rows are all
numeric. Status comes from the Final link text ("Final" or "Final/OT").
"""

import re
from typing import List, Optional

from canonical import Game, canonical_from_br_code

_ROW_RE = re.compile(
    r"^\|\s*\[[^\]]+\]\(https://www\.basketball-reference\.com/teams/(?P<code>[A-Z]{3})/\d{4}\.html\)\s*\|(?P<rest>.*)\|\s*$"
)
_FINAL_LINK_RE = re.compile(
    r"\[(?P<text>Final(?:/OT)?)\]\(https://www\.basketball-reference\.com/boxscores/(?P<gameid>\d{8})(?P<home>[A-Z]{3})\.html\)"
)
_TITLE_RE = re.compile(r"^#\s+NBA Games Played on (?P<month>\w+)\s+(?P<day>\d{1,2}),\s+(?P<year>\d{4})")

_MONTHS = {
    "January": 1, "February": 2, "March": 3, "April": 4, "May": 5, "June": 6,
    "July": 7, "August": 8, "September": 9, "October": 10, "November": 11,
    "December": 12,
}


def _cells_after_team(line: str) -> List[str]:
    """Cells after the team cell for a matched table row line.

    Splits the FULL line on '|' (team display names and links contain no
    pipes), drops the leading empty cell, the team cell, and the trailing
    empty cell. A trailing empty table cell (the home row's empty Final
    column) is preserved as ''.
    """
    parts = [p.strip() for p in line.split("|")]
    return parts[2:-1]


def parse_br_day_text(text: str, source: str = "br-day-text") -> List[Game]:
    """Parse a captured BR day page into Game records (strict)."""
    lines = [ln.rstrip() for ln in text.splitlines()]
    date: Optional[str] = None

    for ln in lines:
        m = _TITLE_RE.match(ln.strip())
        if m:
            date = "%04d-%02d-%02d" % (int(m.group("year")),
                                       _MONTHS[m.group("month")],
                                       int(m.group("day")))
            break
    if date is None:
        raise ValueError("BR day page without a recognizable title date")

    finals_rows = []   # (code, pts, final_link_match or None)
    quarter_rows = []  # (code, [q1, q2, ...])
    for ln in lines:
        row = _ROW_RE.match(ln.strip())
        if not row:
            continue
        cells = _cells_after_team(ln.strip())
        if len(cells) == 2 and cells[0].isdigit():
            final_link = None
            for cell in cells[1:]:
                fm = _FINAL_LINK_RE.search(cell)
                if fm:
                    final_link = fm
                    break
            finals_rows.append((row.group("code"), int(cells[0]), final_link))
        elif len(cells) >= 2 and all(c.isdigit() for c in cells):
            quarter_rows.append((row.group("code"), [int(c) for c in cells]))

    if len(finals_rows) % 2 != 0:
        raise ValueError("odd number of finals rows: %d" % len(finals_rows))

    games: List[Game] = []
    for g in range(len(finals_rows) // 2):
        away_code, away_pts, final_link = finals_rows[2 * g]
        home_code, home_pts, home_link = finals_rows[2 * g + 1]
        status = "Final"
        link = final_link or home_link
        if link is not None:
            status = link.group("text")
            yyyymmdd = link.group("gameid")
            link_home = link.group("home")
            expected_date = "%s-%s-%s" % (yyyymmdd[0:4], yyyymmdd[4:6], yyyymmdd[6:8])
            if expected_date != date:
                raise ValueError("box-score link date %s != page date %s"
                                 % (expected_date, date))
            if link_home != home_code:
                raise ValueError("box-score link home %s != row home %s (%s)"
                                 % (link_home, home_code, expected_date))
        # Quarter lines for this game: the next two quarter rows must match codes.
        away_q = home_q = None
        qi = 2 * g
        if qi + 1 < len(quarter_rows):
            if quarter_rows[qi][0] == away_code and quarter_rows[qi + 1][0] == home_code:
                away_q, home_q = quarter_rows[qi][1], quarter_rows[qi + 1][1]
                if sum(away_q) != away_pts:
                    raise ValueError("BR quarter sum != final for %s (%s)"
                                     % (away_code, date))
                if sum(home_q) != home_pts:
                    raise ValueError("BR quarter sum != final for %s (%s)"
                                     % (home_code, date))
        games.append(Game(
            date=date,
            away=canonical_from_br_code(away_code),
            away_pts=away_pts,
            away_quarters=away_q,
            home=canonical_from_br_code(home_code),
            home_pts=home_pts,
            home_quarters=home_q,
            status=status,
            source=source,
        ))
    return games
