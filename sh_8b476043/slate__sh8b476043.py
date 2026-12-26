"""Today's slate: full-game + player-prop markets with price USD x
seconds-to-close, across NBA / NFL / NCAAF / MBB / WBB plus every
non-sports Kalshi category in the mandate.

Two clocks matter and they disagree in the committed DB:
  * game date (encoded in the ticker, e.g. KXNBAGAME-26DEC26...)
  * Kalshi close_time (1-3 days AFTER tip for game markets)
The slate therefore keys sports markets by ticker game-date and reports
seconds-to-close to Kalshi close_time explicitly, flagging the lag.

market_kind in the DB is NULL for ~99.8% of rows, so kind is classified
here from series_ticker with transparent rules (see classify_series).
"""
from __future__ import annotations

import re
from collections import Counter

from .core__sh8b476043 import is_valid_book, parse_ts, rows

# ---------------------------------------------------------------------------
# ESPN scoreboards fetched 2026-12-26 via fetch_page (Tier-B single source,
# NOT Tier-A verified; spreads/totals are DraftKings odds *displayed by*
# ESPN, never Kalshi prices). Transcribed fields only; in-progress scores
# are as displayed at retrieval (~21:24-21:40 UTC).
ESPN_SOURCES = {
    "NBA": "https://www.espn.com/nba/scoreboard/_/date/20261226",
    "NFL": "https://www.espn.com/nfl/scoreboard/_/date/20261226",
    "NCAAF": "https://www.espn.com/college-football/scoreboard/_/date/20261226",
    "MBB": "https://www.espn.com/mens-college-basketball/scoreboard/_/date/20261226",
    "WBB": "https://www.espn.com/womens-college-basketball/scoreboard/_/date/20261226",
    "NBA_20261225_finals": "https://www.espn.com/nba/scoreboard/_/date/20261225",
}

ESPN_TODAY_20261226 = [
    # league, away, home, status_at_fetch, score, venue/spread note, espn_game_id
    ("NBA", "Portland Trail Blazers", "Washington Wizards", "Final",
     "POR 113 @ WSH 123 (22/34/28/29 vs 36/28/31/28)", "Capital One Arena, Washington DC", "401910187"),
    ("NBA", "Charlotte Hornets", "Atlanta Hawks", "In progress 2Q ~3:30 left at fetch",
     "CHA 56 @ ATL 53 (36/20 vs 37/16)", "State Farm Arena (DK: - no line shown in fetch)", "401910188"),
    ("NBA", "Indiana Pacers", "Utah Jazz", "Scheduled 5:00 PM ET",
     "—", "Delta Center, Salt Lake City; DK IND -2.5, O/U 232.5", "401910189"),
    ("NBA", "New Orleans Pelicans", "Brooklyn Nets", "Scheduled 6:00 PM ET",
     "—", "Barclays Center, Brooklyn; DK BKN -1.5, O/U 223.5", "401910190"),
    ("NBA", "Toronto Raptors", "Orlando Magic", "Scheduled 7:00 PM ET",
     "—", "Kia Center, Orlando; DK ORL -3.5, O/U 216.5", "401910191"),
    ("NBA", "Detroit Pistons", "Chicago Bulls", "Scheduled 8:00 PM ET",
     "—", "United Center, Chicago; DK DET -4.5, O/U 225.5", "401910192"),
    ("NBA", "Phoenix Suns", "Dallas Mavericks", "Scheduled 8:00 PM ET",
     "—", "American Airlines Center, Dallas; DK DAL -2.5, O/U 220.5", "401910193"),
    ("NBA", "Memphis Grizzlies", "LA Clippers", "Scheduled 10:30 PM ET",
     "—", "Intuit Dome, Inglewood; DK MEM -9.5, O/U 221.5", "401910194"),
    ("NFL", "Cincinnati Bengals", "Indianapolis Colts", "Scheduled 4:30 PM ET",
     "—", "Lucas Oil Stadium, Indianapolis; DK CIN -9.5, O/U 53.5", "401873145"),
    ("NFL", "Washington Commanders", "Minnesota Vikings", "Scheduled 8:00 PM ET",
     "—", "U.S. Bank Stadium, Minneapolis; DK MIN -7, O/U 41.5", "401873147"),
    ("NCAAF", "James Madison", "Pittsburgh (Pitt)", "In progress 3Q 8:40 left at fetch",
     "JMU 21 @ PITT 10 (7/14/0 vs 0/10/0)", "Wasabi Fenway Bowl (neutral)", "401874418"),
    ("NCAAF", "Illinois", "North Carolina", "In progress 2Q 8:57 left at fetch",
     "ILL 14 @ UNC 7 (7/7 vs 7/0)", "Duke's Mayo Bowl (neutral)", "401874419"),
    ("NCAAF", "Marshall", "Central Michigan", "Scheduled 5:30 PM ET",
     "—", "68 Ventures Bowl, Mobile AL; DK MRSH -7, O/U 42.5", "—"),
    ("MBB", "—", "—", "No games on 2026-12-26 (ESPN scoreboard, verified negative)", "—", "holiday break", "—"),
    ("WBB", "—", "—", "No games on 2026-12-26 (ESPN scoreboard, verified negative)", "—", "holiday break", "—"),
]

ESPN_NBA_FINALS_20261225 = [
    ("San Antonio Spurs", "New York Knicks", "SA 93 @ NY 91", "21/33/14/25 vs 18/24/19/30", "401909097"),
    ("Miami Heat", "Boston Celtics", "MIA 85 @ BOS 131", "24/17/18/26 vs 33/27/33/38", "401909098"),
    ("Philadelphia 76ers", "Los Angeles Lakers", "PHI 126 @ LAL 104", "26/37/32/31 vs 39/22/27/16", "401909099"),
    ("Oklahoma City Thunder", "Minnesota Timberwolves", "OKC 114 @ MIN 107", "26/26/28/34 vs 35/21/22/29", "401909100"),
    ("Denver Nuggets", "Golden State Warriors", "DEN 116 @ GSW 108", "24/31/37/24 vs 30/29/25/24", "401909101"),
]

# Series classification (transparent rules; DB market_kind is ~all NULL).
PROP_TOKENS = ("PTS", "REB", "AST", "3PT", "PRA", "STL", "BLK", "PASSYDS", "RSHYDS",
               "RECYDS", "REC", "RUSH", "TD", "PTRIPLE", "DOUBLE")
GAME_SERIES_SUFFIXES = ("GAME",)
TOTAL_TOKENS = ("TOTAL", "SPREAD", "TEAMTOTAL", "1H", "2H", "1Q", "2Q", "3Q", "4Q")


def classify_series(series_ticker, ticker=""):
    s = (series_ticker or ticker or "").upper()
    if s.startswith(("KXHIGH", "KXLOW", "KXRAIN", "KXWIND", "KXPRECIP", "KXTXERCOT")):
        return "weather"
    if "GAME" in s and not any(t in s for t in ("TOTAL", "SPREAD")):
        return "full_game"
    if any(t in s for t in TOTAL_TOKENS):
        # prop series such as KXNBAPTSPROT contain no TOTAL token; game
        # totals/spreads do. Player props below take precedence when a
        # player-stat token is present without TOTAL/SPREAD.
        if "TOTAL" in s or "SPREAD" in s or "TEAMTOTAL" in s:
            return "game_total_or_spread"
    if any(t in s for t in PROP_TOKENS):
        return "player_prop"
    if s.startswith(("KXNBA", "KXNFL", "KXNCAA")):
        return "sports_other"
    return "other"


_TICKER_DATE_RE = re.compile(r"-(\d{2})(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)(\d{2})", re.I)
_MONTHS = {m: i + 1 for i, m in enumerate(
    ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"])}


def ticker_game_date(ticker):
    """'KXNBAGAME-26DEC26-PHX' -> '2026-12-26' (year 20YY), else None."""
    m = _TICKER_DATE_RE.search(ticker or "")
    if not m:
        return None
    day, mon, yy = int(m.group(1)), _MONTHS[m.group(2).upper()], int(m.group(3))
    return f"{2000 + yy:04d}-{mon:02d}-{day:02d}"


SPORTS_LEAGUE_BY_PREFIX = (
    ("KXNBA", "NBA"), ("KXNFL", "NFL"), ("KXNCAAF", "NCAA Football"),
    ("KXNCAAM", "NCAA Men's Basketball"), ("KXNCAAWB", "NCAA Women's Basketball"),
    ("KXNCAAW", "NCAA Women's Basketball"),
)


def sports_league(series_ticker, ticker=""):
    s = (series_ticker or ticker or "").upper()
    for prefix, league in SPORTS_LEAGUE_BY_PREFIX:
        if s.startswith(prefix):
            return league
    return None


def _market_row(m, as_of_ts, kind, league):
    close_ts = parse_ts(m.get("close_time"))
    secs = round(close_ts - as_of_ts, 1) if close_ts is not None else None
    bid, ask = m.get("yes_bid"), m.get("yes_ask")
    mid = m.get("yes_mid")
    if mid is None and bid is not None and ask is not None:
        mid = round((float(bid) + float(ask)) / 2.0, 4)
    return {
        "ticker": m.get("ticker"), "title": m.get("title"),
        "series_ticker": m.get("series_ticker"), "kind": kind, "league": league,
        "stored_category": m.get("category"), "stored_market_kind": m.get("market_kind"),
        "yes_bid_usd": bid, "yes_ask_usd": ask, "yes_mid_usd": mid,
        "last_price_usd": m.get("last_price"),
        "spread_usd": round(float(ask) - float(bid), 4) if bid is not None and ask is not None else None,
        "valid_book": is_valid_book(bid, ask),
        "open_interest": m.get("open_interest"), "volume": m.get("volume"),
        "close_time": m.get("close_time"), "seconds_to_close": secs,
        "game_date_from_ticker": ticker_game_date(m.get("ticker") or ""),
        "source": m.get("source"),
    }


def daily_slate(conn, as_of_ts, slate_date="2026-12-26"):
    """Kalshi-demo markets for the slate date: nothing is fetched live;
    this slices the committed DB snapshot (retrieved_at <= ~21:21 UTC on
    the slate date, per markets.retrieved_at max)."""
    markets = rows(conn, "SELECT ticker,title,series_ticker,category,market_kind,"
                         "yes_bid,yes_ask,yes_mid,last_price,open_interest,volume,"
                         "close_time,source FROM markets")
    closing_today, sports_today, valid_future = [], [], []
    kind_counts, league_kind_counts = Counter(), Counter()
    for m in markets:
        kind = classify_series(m.get("series_ticker"), m.get("ticker"))
        league = sports_league(m.get("series_ticker"), m.get("ticker"))
        r = _market_row(m, as_of_ts, kind, league)
        kind_counts[kind] += 1
        if league:
            league_kind_counts[(league, kind)] += 1
        close_date = (m.get("close_time") or "")[:10]
        if close_date == slate_date:
            closing_today.append(r)
        if league and r["game_date_from_ticker"] == slate_date:
            sports_today.append(r)
        if r["valid_book"] and (r["seconds_to_close"] is None or r["seconds_to_close"] > 0):
            valid_future.append(r)
    def by_close(rs):
        return sorted(rs, key=lambda r: (r["seconds_to_close"] is None, r["seconds_to_close"]))
    return {
        "slate_date": slate_date, "as_of_ts": as_of_ts,
        "note": ("Sports markets are keyed by ticker game-date because Kalshi "
                 "close_time for game markets lags tip by ~1-3 days in this "
                 "snapshot; seconds_to_close is measured to Kalshi close_time "
                 "and is therefore NOT seconds-to-tip."),
        "total_markets_in_db": len(markets),
        "market_kind_stored_null": sum(1 for m in markets if not m.get("market_kind")),
        "kind_counts_classified": dict(kind_counts),
        "league_kind_counts": {f"{k[0]}|{k[1]}": v for k, v in sorted(league_kind_counts.items())},
        "closing_today_count": len(closing_today),
        "closing_today_by_kind": dict(Counter(r["kind"] for r in closing_today)),
        "closing_today_valid_books": sum(1 for r in closing_today if r["valid_book"]),
        "closing_today": by_close(closing_today),
        "sports_game_date_today_count": len(sports_today),
        "sports_game_date_today_by_league_kind": dict(
            Counter(f"{r['league']}|{r['kind']}" for r in sports_today)),
        "sports_game_date_today_valid_books": sum(1 for r in sports_today if r["valid_book"]),
        "sports_full_game_today": by_close([r for r in sports_today if r["kind"] == "full_game"]),
        "sports_props_today": by_close([r for r in sports_today if r["kind"] == "player_prop"])[:300],
        "sports_props_today_total": sum(1 for r in sports_today if r["kind"] == "player_prop"),
        "sports_props_today_valid_books_total": sum(1 for r in sports_today if r["kind"] == "player_prop" and r["valid_book"]),
        "sports_props_today_truncated_to": 300,
        "sports_totals_spreads_today_total": sum(1 for r in sports_today if r["kind"] == "game_total_or_spread"),
        "sports_totals_spreads_today": by_close(
            [r for r in sports_today if r["kind"] == "game_total_or_spread"])[:300],
        "all_valid_books_future_close": len(valid_future),
        "espn_today": ESPN_TODAY_20261226,
        "espn_sources": ESPN_SOURCES,
        "espn_nba_finals_20261225": ESPN_NBA_FINALS_20261225,
    }


# Mandate non-sports categories -> series-prefix evidence groups observed in
# the committed demo ingest (titles verified by session 3907b619; prefixes
# re-counted here from the DB itself, not trusted from stored category).
# Evidence-based ONLY (checked 2026-12-26 against the committed snapshot):
# categories with zero matching series in the DB are listed under
# ABSENT_IN_SNAPSHOT with the search that was run, never padded with
# guessed prefixes.
REQUESTED_CATEGORIES = {
    "Weather": ("KXHIGH", "KXLOW", "KXRAIN", "KXWIND", "KXPRECIP", "KXTXERCOT", "*SNOW"),
    "Culture": ("KXYTVIEWS",),
    "Crypto": ("KXBTC", "KXETH", "KXXRP", "KXSOL", "KXBNB", "KXHYPE", "KXDOGE",
               "KXSHIBA", "KXCRYPTOLEAD"),
    "Elections/Politics": ("KXTRUMP", "KXVHAPRPOTUS", "KXAPRPOTUS", "KXEOWEEK"),
    "Economics": ("KXTSAD", "KXSUEZ", "KXTAIWANSTRAIT", "KXPANAMA", "KXBABELMANDEB", "KXHORMUZ"),
    "Commodities": ("KXWTIW", "KXAAAGAS", "KXDIESEL"),
    "Perps/Futures": ("KXDEMOFUT",),
}
ABSENT_IN_SNAPSHOT = {
    "Tech/Science": "no series_ticker LIKE 'KXAI%|KXTECH%|%GPT%' and no title hits (searched 2026-12-26)",
    "Mentions": "no series_ticker LIKE '%MENTION%' and no 'mention' titles",
    "Finance": "no '%SPX%|%INX%|%NASDAQ%|%DOW%|%VIX%' series",
    "Companies": "no '%EARN%|KXCOMPANY%' series (single-company generation series KXTLNA exists under energy, n=3)",
    "Invest (index/ETF-style)": "no '%ETF%' series; SPX/INX absent as above",
    "Economics (Fed/CPI)": "no '%FED%|%CPI%' series and no 'Federal Reserve/inflation' titles in snapshot",
    "Commodities (gold/oil spot)": "no '%GOLD%|%OIL%' series (WTI futures-style KXWTIW present, see above)",
}


def category_coverage(conn, as_of_ts):
    markets = rows(conn, "SELECT ticker,series_ticker,category,yes_bid,yes_ask,"
                         "yes_mid,last_price,close_time,open_interest FROM markets "
                         "WHERE source='kalshi_demo'")
    out = {}
    for cat, prefixes in REQUESTED_CATEGORIES.items():
        matched = []
        for m in markets:
            s = (m.get("series_ticker") or m.get("ticker") or "").upper()
            if any(s.startswith(p) for p in prefixes):
                matched.append(m)
        future = [m for m in matched
                  if (parse_ts(m.get("close_time")) or 0) > as_of_ts]
        valid = [m for m in future if is_valid_book(m.get("yes_bid"), m.get("yes_ask"))]
        examples = []
        for m in sorted(valid, key=lambda x: parse_ts(x.get("close_time")) or 0)[:5]:
            r = _market_row(m, as_of_ts, classify_series(m.get("series_ticker"), m.get("ticker")), None)
            examples.append(r)
        out[cat] = {
            "prefixes": list(prefixes), "markets_in_db": len(matched),
            "future_close": len(future), "future_valid_books": len(valid),
            "examples_valid_future": examples,
        }
    return {"requested_categories": out,
            "stored_category_counts": dict(Counter((m.get("category") or "Other") for m in markets))}


def nine_of_ten_parlay_candidates(conn):
    """Players-table legs cleared >=9 of last 10. In the committed DB every
    players row is SEED_SYNTHETIC, so these are schema/method exhibits,
    never bettable legs. Leg prob = empirical over-rate (count/10); the
    naive product and the independence caveat are printed, never hidden."""
    players = rows(conn, "SELECT * FROM players")
    import json as _json
    legs = []
    for p in players:
        try:
            counts = _json.loads(p.get("last10_over_counts") or "{}")
        except Exception:
            counts = {}
        for stat_line, cnt in (counts or {}).items():
            if isinstance(cnt, (int, float)) and cnt >= 9:
                legs.append({"player": p.get("name"), "player_id": p.get("player_id"),
                             "team": p.get("team"), "league": p.get("league"),
                             "stat_line": stat_line, "last10_over": cnt,
                             "empirical_p": cnt / 10.0, "source": p.get("source"),
                             "season_ppg": p.get("season_ppg"), "season_sd": p.get("season_sd"),
                             "career_ppg": p.get("career_ppg")})
    legs.sort(key=lambda x: (-x["last10_over"], x["player"] or ""))
    naive = 1.0
    for leg in legs[:3]:
        naive *= leg["empirical_p"]
    return {
        "provenance_warning": "ALL players rows in the committed DB are SEED_SYNTHETIC; "
                              "player_game_stats has 0 verified rows. Real 9-of-10 legs "
                              "require official per-game logs (Tier-A) — absent today.",
        "n_legs_ge_9_of_10": len(legs),
        "legs": legs,
        "top3_naive_product": round(naive, 6) if legs else None,
        "note": "Naive product assumes independence; canonical pricing measures joint "
                "probability in-simulation (shared pace factor). Printed here only to "
                "show the arithmetic the honest price must beat.",
    }
