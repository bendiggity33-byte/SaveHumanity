"""Match Kalshi markets to games (league, away, home).

Evidence (main-lineage live samples, Dec 2026): market titles look like
"yes Minnesota,yes Philadelphia"; tickers embed team codes and a leg suffix,
e.g. KXEBASKETBALLGAME-26DEC251820CLYDMICK-CLYD (one YES market per team).
Matcher order: (1) title contains both teams' distinctive names; (2) ticker
contains both teams' codes. The YES leg is read from the ticker suffix or the
single-team title so P(home) can be derived from either leg's mid.
Abbreviation map = ESPN-style codes (matcher aid only; title match is primary,
and NCAA schools match on names)."""
from __future__ import annotations
import re

NBA_CODES = {  # full normalized team name -> code(s)
    "atlanta hawks": ["ATL"], "boston celtics": ["BOS"], "brooklyn nets": ["BKN", "BRK"],
    "charlotte hornets": ["CHA"], "chicago bulls": ["CHI"], "cleveland cavaliers": ["CLE"],
    "dallas mavericks": ["DAL"], "denver nuggets": ["DEN"], "detroit pistons": ["DET"],
    "golden state warriors": ["GSW", "GS"], "houston rockets": ["HOU"], "indiana pacers": ["IND"],
    "la clippers": ["LAC"], "los angeles clippers": ["LAC"], "los angeles lakers": ["LAL"],
    "memphis grizzlies": ["MEM"], "miami heat": ["MIA"], "milwaukee bucks": ["MIL"],
    "minnesota timberwolves": ["MIN"], "new orleans pelicans": ["NOP", "NO"],
    "new york knicks": ["NYK"], "oklahoma city thunder": ["OKC"],
    "orlando magic": ["ORL"], "philadelphia 76ers": ["PHI"], "phoenix suns": ["PHX"],
    "portland trail blazers": ["POR"], "sacramento kings": ["SAC"], "san antonio spurs": ["SAS"],
    "toronto raptors": ["TOR"], "utah jazz": ["UTA", "UTAH"], "washington wizards": ["WAS", "WSH"],
}
NFL_CODES = {
    "arizona cardinals": ["ARI"], "atlanta falcons": ["ATL"], "baltimore ravens": ["BAL"],
    "buffalo bills": ["BUF"], "carolina panthers": ["CAR"], "chicago bears": ["CHI"],
    "cincinnati bengals": ["CIN"], "cleveland browns": ["CLE"], "dallas cowboys": ["DAL"],
    "denver broncos": ["DEN"], "detroit lions": ["DET"], "green bay packers": ["GB", "GBB"],
    "houston texans": ["HOU"], "indianapolis colts": ["IND"], "jacksonville jaguars": ["JAX"],
    "kansas city chiefs": ["KC", "KCC"], "las vegas raiders": ["LV", "LVR"],
    "los angeles chargers": ["LAC"], "los angeles rams": ["LAR"], "miami dolphins": ["MIA"],
    "minnesota vikings": ["MIN"], "new england patriots": ["NE", "NEP"],
    "new orleans saints": ["NO", "NOS"], "new york giants": ["NYG"], "new york jets": ["NYJ"],
    "philadelphia eagles": ["PHI"], "pittsburgh steelers": ["PIT"], "san francisco 49ers": ["SF", "SFF"],
    "seattle seahawks": ["SEA"], "tampa bay buccaneers": ["TB", "TBB"],
    "tennessee titans": ["TEN"], "washington commanders": ["WAS", "WSH"],
}
LEAGUE_SERIES_HINTS = {"NBA": ["NBAGAME", "NBA"], "NFL": ["NFLGAME", "NFL"],
                       "NCAAF": ["CFBGAME", "NCAAF"], "NCAA_MBB": ["NCAA", "MBB", "CBB"],
                       "NCAA_WBB": ["NCAA", "WBB", "WBBGAME"]}

def _norm(s: str) -> str: return re.sub(r"[^a-z0-9 ]", " ", (s or "").lower()).strip()

def team_codes(team: str, league: str) -> list[str]:
    table = NBA_CODES if league == "NBA" else NFL_CODES if league == "NFL" else {}
    return table.get(_norm(team), [])

def distinctive_tokens(team: str) -> list[str]:
    """Name tokens likely to appear in titles: last word (e.g. 'Celtics'), plus full city for schools."""
    n = _norm(team)
    parts = n.split()
    toks = []
    if parts: toks.append(parts[-1])
    if len(parts) >= 2: toks.append(parts[0] + " " + parts[-1])
    # city-only token helps NCAA (e.g. 'duke' is single word anyway)
    if parts: toks.append(parts[0])
    return [t for t in toks if len(t) >= 3]

def _title_has_team(title_n: str, team: str) -> bool:
    return any(re.search(rf"\b{re.escape(t)}\b", title_n) for t in distinctive_tokens(team))

def leg_team(ticker: str, title: str, home: str, away: str, league: str) -> str | None:
    """Which team this YES market is on, if determinable."""
    suffix = (ticker.rsplit("-", 1)[-1] or "").upper()
    for team in (home, away):
        if suffix and suffix in [c.upper() for c in team_codes(team, league)]:
            return team
        if suffix and _norm(team).split()[-1].upper() == suffix:
            return team
    tn = _norm(title)
    # single-leg title: "yes <team>" without the opponent
    h_hit, a_hit = _title_has_team(tn, home), _title_has_team(tn, away)
    if h_hit and not a_hit: return home
    if a_hit and not h_hit: return away
    return None

def match_market(candidates: list[dict], league: str, home: str, away: str) -> dict | None:
    """candidates: [{ticker, title, series_ticker, yes_mid}] (latest per ticker).
    Returns {ticker, title, yes_mid, leg_team, p_home, how} best match or None.
    p_home derived from the leg mid (1-mid if leg is away)."""
    hints = LEAGUE_SERIES_HINTS.get(league, [])
    hc, ac = team_codes(home, league), team_codes(away, league)
    best = None
    for cand in candidates:
        ticker = cand.get("ticker") or ""
        title = cand.get("title") or ""
        mid = cand.get("yes_mid")
        if mid is None: continue
        series = (cand.get("series_ticker") or "").upper()
        hint_bonus = 1 if any(h in series or h in ticker.upper() for h in hints) else 0
        tn = _norm(title); tk = ticker.upper()
        title_hit = _title_has_team(tn, home) and _title_has_team(tn, away)
        code_hit = bool(hc) and bool(ac) and any(c.upper() in tk for c in hc) and any(c.upper() in tk for c in ac)
        if not (title_hit or code_hit): continue
        leg = leg_team(ticker, title, home, away, league)
        score = (2 if title_hit else 0) + (1 if code_hit else 0) + hint_bonus + (1 if leg else 0)
        p_home = None
        if leg == home: p_home = float(mid)
        elif leg == away: p_home = 1.0 - float(mid)
        rec = {"ticker": ticker, "title": title, "yes_mid": float(mid), "leg_team": leg,
               "p_home": p_home, "how": "title" if title_hit else "codes", "score": score}
        if best is None or score > best["score"]: best = rec
    return best

def match_prop(candidates: list[dict], player: str, stat: str = "pts") -> dict | None:
    """Best-effort Kalshi player-prop matcher. Live prop titles/structures vary by series;
    we require the player's surname in the title (or ticker) and an over/points hint when
    available. Returns {ticker, yes_mid(=P(over)), how} or None — unmatched props are
    projection-only by design (never forced into a bet)."""
    surname = _norm(player).split()[-1] if _norm(player) else ""
    if len(surname) < 3: return None
    best = None
    for cand in candidates:
        mid = cand.get("yes_mid")
        if mid is None: continue
        hay = _norm((cand.get("title") or "") + " " + (cand.get("ticker") or ""))
        if surname not in hay: continue
        score = 2
        if any(w in hay for w in ("pts", "points", "over", "o/u")): score += 1
        rec = {"ticker": cand.get("ticker"), "title": cand.get("title"), "yes_mid": float(mid),
               "how": "prop-title", "score": score}
        if best is None or score > best["score"]: best = rec
    return best
