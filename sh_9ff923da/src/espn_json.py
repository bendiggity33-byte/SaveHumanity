"""Parser for the ESPN site.api scoreboard JSON (the Actions-runtime path).

Endpoint (verified live 2026-12-26, claim issue #116):
    https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates={YYYYMMDD}

Date-window finding (the "400 bug" of issue #97):
    * dates={YYYYMMDD}            -> 200 OK (single date)
    * dates={YYYYMMDD}-{YYYYMMDD} -> 400 (range syntax rejected)
    * dates={YYYYMMDD},{YYYYMMDD} -> rejected (transport failure x2 when probed;
      exact status recorded per-run by the workflow probe)
    => multi-day windows MUST be built from one request per day.

Relevant JSON shape (verified against the live 20261225 and 20261223 responses):
    events[]:
      date: "2026-12-25T17:00Z"
      competitions[]:
        competitors[]:
          homeAway: "home" | "away"
          team: {abbreviation: "SA", displayName: "San Antonio Spurs"}
          score: "93"                      <- string
          linescores[]: {displayValue: "21", period: 1}
        status: {type: {name: "STATUS_FINAL", state: "post", completed: true}}
Only STATUS_FINAL games are returned (in-progress or postponed games are skipped
and their ids recorded in skipped_events so coverage stays measurable).
"""

import json
from typing import List

from canonical import Game, canonical_from_espn_abbrev


def parse_espn_scoreboard_json(payload: dict, source: str = "espn-site-api-json") -> List[Game]:
    """Parse a site.api scoreboard JSON payload (already json.load-ed) into Games."""
    games: List[Game] = []
    for event in payload.get("events", []):
        event_date = event.get("date", "")[:10]
        if not event_date:
            raise ValueError("event without date: %r" % event.get("id"))
        for competition in event.get("competitions", []):
            status_type = (competition.get("status", {})
                                  .get("type", {})
                                  .get("name", ""))
            if status_type != "STATUS_FINAL":
                continue  # not a final score; agreement study compares finals only
            competitors = competition.get("competitors", [])
            if len(competitors) != 2:
                raise ValueError(
                    "expected 2 competitors in event %s" % event.get("id"))
            parsed = {}
            for comp in competitors:
                home_away = comp.get("homeAway")
                if home_away not in ("home", "away"):
                    raise ValueError("competitor without homeAway in event %s"
                                     % event.get("id"))
                abbrev = comp.get("team", {}).get("abbreviation")
                if not abbrev:
                    raise ValueError("competitor without team abbreviation in event %s"
                                     % event.get("id"))
                score = comp.get("score")
                if score is None:
                    raise ValueError("competitor without score in event %s"
                                     % event.get("id"))
                linescores = comp.get("linescores", [])
                quarters = None
                if linescores:
                    quarters = [int(ls["displayValue"]) for ls in linescores
                                if "displayValue" in ls]
                parsed[home_away] = {
                    "code": canonical_from_espn_abbrev(abbrev),
                    "pts": int(score),
                    "quarters": quarters,
                }
            if "home" not in parsed or "away" not in parsed:
                raise ValueError("event %s missing home or away competitor"
                                 % event.get("id"))
            status_desc = (competition.get("status", {})
                                    .get("type", {})
                                    .get("detail", "Final"))
            games.append(Game(
                date=event_date,
                away=parsed["away"]["code"],
                away_pts=parsed["away"]["pts"],
                away_quarters=parsed["away"]["quarters"],
                home=parsed["home"]["code"],
                home_pts=parsed["home"]["pts"],
                home_quarters=parsed["home"]["quarters"],
                status=status_desc or "Final",
                source=source,
            ))
    return games
