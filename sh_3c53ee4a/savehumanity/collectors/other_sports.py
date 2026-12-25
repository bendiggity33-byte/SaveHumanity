"""NFL / NCAA official-source collectors (scoreboard + standings level).

Honesty contract: these leagues' machine-readable official feeds are far
less open than the NBA CDN. We define the official entry points and fetch
them with provenance; parsers are intentionally conservative — HTML pages
that cannot be parsed confidently raise/collect nothing rather than
inventing rows. Until a parsed feed is flowing, NFL/NCAA candidates fail
gate G1 (provenance) and are reported as projections only.

  * NFL standings/scores: https://www.nfl.com/standings/league/2026/REG
    and the official scoreboard at https://www.nfl.com/scores/
  * NCAA basketball/football scoreboard + stats hub: https://www.ncaa.com/
    (scoreboard JSON endpoints are undocumented; flagged unverified)
"""
from __future__ import annotations

from .http_client import CollectorError, fetch_bytes
from .provenance import Provenance

NFL_STANDINGS_URL = "https://www.nfl.com/standings/league/{season}/REG"
NFL_SCORES_URL = "https://www.nfl.com/scores/"
NCAA_HUB_URL = "https://www.ncaa.com/scoreboard/basketball-men/d1"
NCAA_WBB_URL = "https://www.ncaa.com/scoreboard/basketball-women/d1"
NCAA_FB_URL = "https://www.ncaa.com/scoreboard/football/fbs"


def fetch_page_snapshot(url: str) -> tuple[str, Provenance]:
    """Fetch an official page verbatim (provenance + sha). Parsing is a
    separate, explicit step so failures are visible, never papered over."""
    raw, prov = fetch_bytes(url)
    return raw.decode("utf-8", "replace"), prov


def extract_simple_scoreboard_rows(html: str) -> list[dict]:
    """Placeholder-safe extractor: returns [] unless rows match a strict
    pattern. (No fabricated rows; [] = 'feed not parsed yet'.)"""
    # Deliberately strict: only well-formed data rows with two scores.
    import re
    rows = []
    for m in re.finditer(r'data-game-id="(\d+)"[^>]*data-home-score="(\d+)"[^>]*data-away-score="(\d+)"', html):
        rows.append({"game_id": m.group(1), "home_score": int(m.group(2)), "away_score": int(m.group(3))})
    return rows
