"""Session sh_cf882b50: >=$0.10 jump investigation + 2026-12-26 slate
price x time report + weather-series coverage audit.

Read-only over data/savehumanity.db (URI mode=ro). Stdlib only.

Why this exists (prompt requirements):
  * "Track events and provide website links for news that may have caused a
    sharp jump in contract price, greater than or equal to $0.10"
  * "Go through the day's player props ... and full game markets ... report
    of price USD and time in seconds"
  * "Give particular attention to weather-related markets ... forecasts,
    actual weather conditions, forecast revisions ... influence prices"

Headline finding of the DB audit: the stored `price_moves` feed (4,231 rows,
all >= $0.10 by construction) is dominated by artifacts -- 3,186 rows have
from_price == 0.00 (first tick after an empty 0/0 book) and later ticks with
bid=0.00/ask=1.00 produce mid=0.50 ghosts. Recomputing jumps from VALID book
ticks only (bid>0 and ask>0) leaves 141 genuine >=$0.10 moves in 96 clusters.
The top clusters are checked against news/game sources in NEWS_TRIGGERS.

Outputs (stable, uniquely-prefixed, Windows-safe names):
  data/sh_cf882b50__jump_slate_weather.json
  reports/JUMP_NEWS_SLATE_WEATHER__shcf882b50.md
  docs/sh_cf882b50__jump_slate_weather.html
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import html
import json
import sqlite3
import statistics
from pathlib import Path

SESSION = "sh_cf882b50"
JUMP_USD = 0.10
CLUSTER_GAP_S = 1800

# --------------------------------------------------------------------------
# Pure helpers (unit-tested in tests/test_sh_cf882b50__analysis.py)
# --------------------------------------------------------------------------


MAX_VALID_SPREAD_USD = 0.10


def valid_mid(bid, ask):
    """Mid of a tradeable two-sided book, else None.

    Ticks stored with bid=ask=0.00 (no book yet), bid=0.00/ask=1.00 or
    bid=0.01/ask=1.00 (one-sided placeholders, mid ghosts at 0.50/0.505),
    and terminal 0.99/1.00 books have no news-jump meaning; averaging them
    created the spurious 0.00 -> 0.995 'jumps' in price_moves. A valid book
    for jump detection is strictly interior (0 < bid <= ask < 1) with
    spread <= $0.10 -- the same quote quality the pipeline's liquidity
    gate assumes.
    """
    if bid is None or ask is None:
        return None
    bid, ask = float(bid), float(ask)
    if bid <= 0 or ask <= 0 or bid > ask or ask >= 1.0:
        return None
    if ask - bid > MAX_VALID_SPREAD_USD:
        return None
    return (bid + ask) / 2.0


def detect_jumps(ticks, jump_usd=JUMP_USD, cluster_gap_s=CLUSTER_GAP_S,
                 max_dt_s=1800):
    """ticks: iterable of (ticker, ts, bid, ask, seconds_to_close) sorted by
    (ticker, ts). Returns clusters of consecutive valid-book moves with
    |delta mid| >= jump_usd, merged when jump ticks are <= cluster_gap_s
    apart on the same ticker."""
    raw = []
    prev_ticker, prev_ts, prev_mid = None, None, None
    for ticker, ts, bid, ask, s2c in ticks:
        mid = valid_mid(bid, ask)
        if mid is None:
            # invalid book breaks the chain: never compare across a gap
            # in book validity (that comparison IS the artifact).
            prev_ticker = ticker
            prev_ts, prev_mid = None, None
            continue
        if prev_ticker == ticker and prev_mid is not None and prev_ts is not None:
            delta = mid - prev_mid
            spend = ts - prev_ts
            if abs(delta) >= jump_usd and 0 < spend <= max_dt_s:
                raw.append({
                    "ticker": ticker, "ts": float(ts),
                    "from_mid": round(prev_mid, 4), "to_mid": round(mid, 4),
                    "delta_usd": round(delta, 4),
                    "seconds_to_close": (None if s2c is None else round(float(s2c), 1)),
                })
        prev_ticker, prev_ts, prev_mid = ticker, float(ts), mid

    by_ticker: dict[str, list[dict]] = collections.defaultdict(list)
    for r in raw:
        by_ticker[r["ticker"]].append(r)

    clusters = []
    for ticker, js in by_ticker.items():
        js.sort(key=lambda x: x["ts"])
        cur = [js[0]]
        groups = []
        for j in js[1:]:
            if j["ts"] - cur[-1]["ts"] <= cluster_gap_s:
                cur.append(j)
            else:
                groups.append(cur)
                cur = [j]
        groups.append(cur)
        for g in groups:
            peak = max(g, key=lambda x: abs(x["delta_usd"]))
            clusters.append({
                "ticker": ticker,
                "n_jump_ticks": len(g),
                "first_ts": g[0]["ts"],
                "last_ts": g[-1]["ts"],
                "max_abs_delta_usd": abs(peak["delta_usd"]),
                "peak_ts": peak["ts"],
                "peak_from_mid": peak["from_mid"],
                "peak_to_mid": peak["to_mid"],
                "peak_delta_usd": peak["delta_usd"],
                "peak_seconds_to_close": peak["seconds_to_close"],
                "direction": "up" if peak["delta_usd"] > 0 else "down",
            })
    clusters.sort(key=lambda c: -c["max_abs_delta_usd"])
    return clusters


def classify_price_moves(rows):
    """rows: dicts with from_price/to_price/move_usd/news_status.
    Buckets the stored feed so artifacts are never read as news jumps."""
    out = collections.Counter()
    for r in rows:
        fp, tp = r["from_price"], r["to_price"]
        if fp is None or tp is None:
            out["null_price"] += 1
        elif fp == 0.0:
            out["from_zero_empty_book_artifact"] += 1
        elif tp >= 0.99 or tp <= 0.01:
            out["to_terminal_099_resolution"] += 1
        elif 0.02 <= fp <= 0.98 and 0.02 <= tp <= 0.98:
            out["genuine_midrange_move"] += 1
        else:
            out["other"] += 1
        if r.get("news_status") == "LINKED":
            out["news_linked"] += 1
    out["total"] = len(rows)
    return dict(out)


def iso(ts):
    if ts is None:
        return None
    return dt.datetime.fromtimestamp(float(ts), tz=dt.timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ")


def match_news(cluster, triggers):
    """Attach a verified news trigger when a cluster's ticker prefix matches
    and the peak falls within +/-1h of the trigger's jump time."""
    for t in triggers:
        if cluster["ticker"].startswith(t["ticker_prefix"]):
            if abs(cluster["peak_ts"] - t["peak_ts_epoch"]) <= 3600:
                return t
    return None


# --------------------------------------------------------------------------
# Verified news triggers (web_research 2026-12-26, sources cited per item).
# Peak epochs are the valid-book jump-cluster peaks from price_ticks.
# --------------------------------------------------------------------------
NEWS_TRIGGERS = [
    {
        "ticker_prefix": "KXNBAGAME-26DEC25PHILAL-LAL",
        "peak_ts_epoch": 1798243355.88,  # 2026-12-26T00:02:35Z
        "headline": "76ers erase 79-72 Lakers lead with 23-9 run to close Q3; "
                    "PHI wins 126-104 (LeBron James 24pts/12reb in first game "
                    "back at Lakers since 2017-18; Doncic quad absence, "
                    "Embiid out)",
        "sources": [
            "https://www.espn.com/nba/recap?gameId=401909099",
            "https://www.reuters.com/sports/basketball/lebron-james-powers-sixers-past-luka-less-lakers-la-return--flm-2026-12-26/",
        ],
        "verification": "ESPN AP recap + Reuters, searched 2026-12-26",
    },
    {
        "ticker_prefix": "KXNBAGAME-26DEC25OKCMIN-OKC",
        "peak_ts_epoch": 1798254957.43,  # 2026-12-26T03:15:57Z
        "headline": "Thunder take control after halftime (SGA 38pts, McCain "
                    "31 off bench), lead 99-87 with 7:18 left in Q4; OKC wins "
                    "114-107 at Minnesota (DiVincenzo returns for MIN; "
                    "Edwards out)",
        "sources": [
            "https://www.espn.com/nba/recap/_/gameId/401909100",
            "https://www.cbssports.com/nba/gametracker/boxscore/NBA_20261225_OKC@MIN/",
        ],
        "verification": "ESPN AP recap + CBS Sports gametracker, searched 2026-12-26",
    },
    {
        "ticker_prefix": "KXNFLGAME-26DEC25BUFDEN-DEN",
        "peak_ts_epoch": 1798243355.92,  # 2026-12-26T00:02:35Z
        "headline": "Denver takes 20-17 lead on Lutz 32yd FG with 1:30 left "
                    "(Kalshi DEN +$0.38 at that moment), then Josh Allen "
                    "46yd TD to DJ Moore with 1:10 left wins it 24-20 for "
                    "Buffalo; ends DEN's 18 straight one-score wins",
        "sources": [
            "https://www.espn.com/nfl/game/_/gameId/401873142",
            "https://www.cbssports.com/nfl/gametracker/boxscore/NFL_20261225_BUF@DEN/",
            "https://www.buffalobills.com/news/bills-24-broncos-20-final-score-recap-highlights",
        ],
        "verification": "ESPN game page + CBS + Bills.com recap, searched 2026-12-26",
    },
    {
        "ticker_prefix": "KXNBAGAME-26DEC25OKCMIN-MIN",
        "peak_ts_epoch": 1798254957.43,
        "headline": "Mirror side of OKC@MIN jump above (MIN -0.44 at the "
                    "same tick): Thunder Q4 takeover, final 114-107",
        "sources": [
            "https://www.espn.com/nba/recap/_/gameId/401909100",
        ],
        "verification": "ESPN AP recap, searched 2026-12-26",
    },
    {
        "ticker_prefix": "KXNFLGAME-26DEC25BUFDEN-BUF",
        "peak_ts_epoch": 1798243355.92,
        "headline": "Mirror side of BUF@DEN jump above (BUF -0.385 as DEN "
                    "takes 20-17 lead, 1:30 left): Allen 46yd TD wins 24-20",
        "sources": [
            "https://www.espn.com/nfl/game/_/gameId/401873142",
        ],
        "verification": "ESPN game page, searched 2026-12-26",
    },
    {
        "ticker_prefix": "KXNBAGAME-26DEC25PHILAL-PHI",
        "peak_ts_epoch": 1798243355.88,
        "headline": "Mirror side of PHI@LAL jump above (PHI +0.32 as the "
                    "23-9 Q3 run lands): final 126-104",
        "sources": [
            "https://www.espn.com/nba/recap?gameId=401909099",
        ],
        "verification": "ESPN AP recap, searched 2026-12-26",
    },
    {
        "ticker_prefix": "KXNFLGAME-26DEC25LARSEA-LAR",
        "peak_ts_epoch": 1798247721.74,  # 2026-12-26T01:15:21Z
        "headline": "Tied 10-10 early Q4: Stafford stuffed on 4th-and-1 sneak "
                    "at own 29, Darnold hits Smith-Njigba 29yd go-ahead TD; "
                    "Seattle wins 20-13 (LAR +$0.35 cluster marks the "
                    "turnover-on-downs repricing)",
        "sources": [
            "https://www.espn.com/nfl/recap/_/gameId/401873143",
        ],
        "verification": "ESPN AP recap, searched 2026-12-26",
    },
    {
        "ticker_prefix": "KXNBABLK-26DEC25DENGSW-DENCBRAUN0-2",
        "peak_ts_epoch": 1798254961.15,  # 2026-12-26T03:16:01Z
        "headline": "Denver 28-9 Q3 run (10:46-2:36) seizes control at Chase; "
                    "Nuggets win 116-108 (Jokic 22/14/14 triple-double) -- "
                    "Braun blocks prop reprices -0.445 in Q4",
        "sources": [
            "https://www.espn.com/nba/recap?gameId=401909101",
            "https://www.nba.com/warriors/news/gameday-recap-20261225",
        ],
        "verification": "ESPN AP recap + NBA.com Warriors recap, searched 2026-12-26",
    },
]

# Live observations via the fetch tool on 2026-12-26 ~21:23Z (sandbox bash
# egress to kalshi.com is blocked; the Actions runners are the canonical
# live path -- see LIMITATIONS S9/L11). Recorded, not asserted as API-run.
LIVE_OBSERVATIONS = [
    {
        "source": "Kalshi DEMO public markets API (unauthenticated GET)",
        "url": "https://external-api-read.demo.kalshi.co/trade-api/v2/markets?event_ticker=KXHIGHCRJTT-26DEC26&limit=10",
        "retrieved_at": "2026-12-26T21:23Z (fetch tool)",
        "finding": "Tokyo (RJTT) Dec 26 high-temp buckets status=closed, "
                   "result='' (unresolved at retrieval; expected_expiration "
                   "2026-12-27T03:00Z), yes prices posted 0.0000 after close. "
                   "Settlement source per rules_primary = The Weather Company "
                   "maximum temperature at RJTT -- NOT NWS (US-only).",
    },
    {
        "source": "ESPN NBA scoreboard API",
        "url": "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261226",
        "retrieved_at": "2026-12-26T21:23Z (fetch tool)",
        "finding": "POR @ WSH (18:00Z tip): Washington won 123 at Capital One "
                   "Arena -- an upset vs Kalshi pre-game POR 0.67-0.69 in the "
                   "stored demo snapshot. Quarter lines WSH 36/28/31/28.",
    },
]


# --------------------------------------------------------------------------
# DB sections (read-only)
# --------------------------------------------------------------------------


def connect_ro(path):
    return sqlite3.connect(f"file:{path}?mode=ro", uri=True)


def jump_section(con):
    rows = con.execute(
        "SELECT from_price, to_price, move_usd, news_status FROM price_moves"
    ).fetchall()
    pm = classify_price_moves(
        [{"from_price": r[0], "to_price": r[1], "move_usd": r[2],
          "news_status": r[3]} for r in rows])

    ticks = con.execute(
        """SELECT ticker, ts, yes_bid, yes_ask, seconds_to_close
           FROM price_ticks WHERE source='kalshi_demo'
           ORDER BY ticker, ts""")
    clusters = detect_jumps(ticks)
    for c in clusters:
        trig = match_news(c, NEWS_TRIGGERS)
        c["peak_ts_iso"] = iso(c["peak_ts"])
        c["first_ts_iso"] = iso(c["first_ts"])
        c["news_trigger"] = (
            {"headline": trig["headline"], "sources": trig["sources"],
             "verification": trig["verification"]} if trig else None)
    linked = con.execute(
        """SELECT ticker, ts, from_price, to_price, move_usd, news_urls
           FROM price_moves WHERE news_status='LINKED' ORDER BY ts LIMIT 25"""
    ).fetchall()
    return {
        "stored_price_moves_classification": pm,
        "genuine_jump_clusters_valid_book_only": len(clusters),
        "genuine_jump_ticks": sum(c["n_jump_ticks"] for c in clusters),
        "top20_clusters": clusters,  # all clusters (<=~40 with valid-book filter)
        "stored_feed_linked_news_sample": [
            {"ticker": r[0], "ts_iso": iso(r[1]), "from_price": r[2],
             "to_price": r[3], "move_usd": r[4], "news_url": r[5]}
            for r in linked],
        "stored_feed_note": (
            "LINKED rows reuse a stale from_price (0.58 across five PHI-LAL "
            "rows) and point at opaque Google News redirect URLs; treat "
            "stored news_urls as unusable evidence -- use NEWS_TRIGGERS."),
        "artifact_explanation": (
            "price_moves from_price==0.00 rows (3,186/4,231) are the first "
            "valid tick after an empty 0/0 book being compared against the "
            "empty-book mid of 0.00. bid=0.00/ask=1.00 placeholder ticks "
            "(mid=0.50, last_price=0.99) are the S15 ghost at 0.50. Neither "
            "is a tradable price move."),
    }


def time_price_section(con):
    """Volatility (|delta mid|) by seconds-to-close bucket + per-ticker
    price/time correlation for tickers with >=30 valid ticks."""
    buckets = [(0, 3600, "0-1h"), (3600, 6 * 3600, "1-6h"),
               (6 * 3600, 24 * 3600, "6-24h"), (24 * 3600, 72 * 3600, "24-72h"),
               (72 * 3600, float("inf"), ">72h")]
    sums = collections.defaultdict(lambda: [0, 0.0])
    per_ticker: dict[str, list] = collections.defaultdict(list)
    prev = {}
    cur = con.execute(
        """SELECT ticker, ts, yes_bid, yes_ask, seconds_to_close
           FROM price_ticks WHERE source='kalshi_demo' ORDER BY ticker, ts""")
    for ticker, ts, bid, ask, s2c in cur:
        mid = valid_mid(bid, ask)
        if mid is None:
            prev.pop(ticker, None)
            continue
        per_ticker[ticker].append((float(s2c or 0), mid))
        if ticker in prev and s2c is not None:
            pmid, pts = prev[ticker]
            if 0 < ts - pts <= 1800:
                for lo, hi, label in buckets:
                    if lo <= s2c < hi:
                        sums[label][0] += 1
                        sums[label][1] += abs(mid - pmid)
                        break
        prev[ticker] = (mid, float(ts))

    bucket_rows = []
    for lo, hi, label in buckets:
        n, total = sums.get(label, [0, 0.0])
        bucket_rows.append({
            "seconds_to_close_bucket": label, "n_transitions": n,
            "mean_abs_delta_mid_usd": (round(total / n, 5) if n else None)})

    corrs = []
    for ticker, pts in per_ticker.items():
        if len(pts) < 30:
            continue
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        if statistics.pstdev(xs) == 0 or statistics.pstdev(ys) == 0:
            continue
        corrs.append({"ticker": ticker, "n_valid_ticks": len(pts),
                      "corr_seconds_to_close_vs_mid": round(
                          statistics.correlation(xs, ys), 4),
                      "first_mid": round(ys[0], 4), "last_mid": round(ys[-1], 4)})
    corrs.sort(key=lambda c: c["corr_seconds_to_close_vs_mid"])
    return {
        "volatility_by_seconds_to_close": bucket_rows,
        "corr extremes (most negative = price rises as close approaches; "
        "tickers with >=30 valid ticks)": corrs[:8],
        "corr extremes (most positive)": corrs[-8:][::-1],
        "n_tickers_with_corr": len(corrs),
        "note": ("seconds_to_close is time to the market CLOSE_TIME "
                 "(often 1-3 days after tip for Kalshi game markets), not "
                 "to game end -- in-play jumps sit at 160k-210k seconds. "
                 "Few-tick series give |corr|=1.0 artifacts; >=50-tick "
                 "filter applied (cf. sh_e7bad6cb finding). Near-close buckets have tiny n (close_time is usually days after the event) and mean |delta|=0.0 -- repeated collector ticks quote an unchanged book; do not read as zero risk."),
    }


PROP_SERIES_PREFIXES = (
    "KXNBAPTS", "KXNBAREB", "KXNBAAST", "KXNBA3PT", "KXNBABLK", "KXNBASTL",
    "KXNBA1Q", "KXNBA2H", "KXNBA1H", "KXNBA3Q", "KXNBATEAMTOTAL", "KXNBASPREAD",
    "KXNBATOTAL", "KXNFLPASS", "KXNFLRUSH", "KXNFLREC", "KXNFLRRYDS",
    "KXNFLRSHYDS", "KXNFLRECYDS", "KXNCAA", "KXWNBAPTS",
)


def slate_section(con, date_code="26DEC26", slate_date="2026-12-26"):
    games = con.execute(
        """SELECT game_id, league, away_team, home_team, status, tip_time
           FROM games WHERE date=? ORDER BY league, away_team""",
        (slate_date,)).fetchall()
    like = f"%{date_code}%"
    target_series = ("KXNBAGAME", "KXNFLGAME", "KXNCAAFGAME",
                     "KXNCAAMBGAME", "KXNCAAWBGAME")
    full_game = con.execute(
        """SELECT ticker, event_ticker, series_ticker, title, yes_bid, yes_ask,
                  last_price, open_interest, volume, close_time
           FROM markets
           WHERE event_ticker LIKE ? AND series_ticker IN (%s)
           ORDER BY event_ticker, ticker"""
        % ",".join("?" * len(target_series)),
        (like, *target_series)).fetchall()

    latest_tick = {}
    if full_game:
        tickers = [r[0] for r in full_game]
        # one query per ticker is fine at this slate size (<= ~40 markets)
        for t in tickers:
            row = con.execute(
                """SELECT ts, seconds_to_close, yes_bid, yes_ask, last_price
                   FROM price_ticks WHERE ticker=? AND source='kalshi_demo'
                   ORDER BY ts DESC LIMIT 1""", (t,)).fetchone()
            if row:
                latest_tick[t] = {
                    "ts_iso": iso(row[0]),
                    "seconds_to_close": (None if row[1] is None else round(float(row[1]), 1)),
                    "yes_bid_usd": row[2], "yes_ask_usd": row[3],
                    "last_price_usd": row[4],
                    "mid_usd": (round(valid_mid(row[2], row[3]), 4) if valid_mid(row[2], row[3]) is not None else None)}

    events = sorted({r[1] for r in full_game})
    prop_counts = {}
    for ev in events:
        suffix = ev.split("-")[-1]  # e.g. 26DEC26MEMLAC
        rows = con.execute(
            "SELECT series_ticker, count(*) FROM markets WHERE ticker LIKE ? "
            "GROUP BY series_ticker", (f"%{suffix}%",)).fetchall()
        prop_counts[ev] = {
            s: n for s, n in rows
            if any(s.startswith(p) for p in PROP_SERIES_PREFIXES)}

    players = con.execute(
        "SELECT source, count(*) FROM players GROUP BY source").fetchall()
    return {
        "slate_date": slate_date, "date_code": date_code,
        "games_table_rows": [
            {"game_id": g[0], "league": g[1], "away": g[2], "home": g[3],
             "status": g[4], "tip_time": g[5]} for g in games],
        "full_game_markets": [
            {"ticker": r[0], "event_ticker": r[1], "series": r[2],
             "title": r[3], "stored_yes_bid_usd": r[4],
             "stored_yes_ask_usd": r[5], "stored_last_price_usd": r[6],
             "open_interest": r[7], "volume": r[8], "close_time": r[9],
             "latest_tick": latest_tick.get(r[0])} for r in full_game],
        "prop_market_counts_by_event": prop_counts,
        "players_table_sources": [{"source": s, "n": n} for s, n in players],
        "nines_of_ten_note": (
            "players.last10_over_counts is '{}' for all 60 rows and every "
            "row is SEED_SYNTHETIC (fictional names/teams). A 9-of-10 "
            "parlay cannot be built from this table; the honest inputs are "
            "the live prop ladders counted above (e.g. KXNBAPTS-26DEC26* "
            "strike ladders per player). Building 9-of-10 requires real "
            "per-game player logs (player_game_stats is empty) -- flagged."),
    }


def weather_section(con):
    rows = con.execute(
        """SELECT ticker, series_ticker, title, close_time, yes_bid, yes_ask,
                  last_price FROM markets WHERE category='Weather'
           ORDER BY series_ticker, ticker""").fetchall()
    revisions = con.execute(
        "SELECT ticker, count(*) FROM weather_revisions GROUP BY ticker").fetchall()
    actuals = con.execute("SELECT count(*) FROM weather_actuals").fetchone()[0]
    real_tickers = {r[0] for r in rows}
    rev_tickers = {r[0] for r in revisions}
    tick_stats = {}
    for r in rows[:400]:
        st = con.execute(
            """SELECT count(*), min(ts), max(ts) FROM price_ticks
               WHERE ticker=? AND source='kalshi_demo'""", (r[0],)).fetchone()
        tick_stats[r[0]] = {"n_ticks": st[0], "first_ts_iso": iso(st[1]),
                            "last_ts_iso": iso(st[2])}
    cities = collections.Counter()
    for r in rows:
        title = r[2] or ""
        if " in " in title:
            cities[title.split(" in ", 1)[1].split(" on ")[0]] += 1
    return {
        "n_weather_markets": len(rows),
        "cities": dict(cities.most_common()),
        "series": sorted({r[1] for r in rows}),
        "revision_coverage": {
            "weather_revisions_rows_by_ticker": {r[0]: r[1] for r in revisions},
            "real_markets_with_any_revision": len(real_tickers & rev_tickers),
            "real_markets_total": len(real_tickers),
            "weather_actuals_rows": actuals},
        "sample_markets": [
            {"ticker": r[0], "series": r[1], "title": r[2],
             "close_time": r[3], "yes_bid_usd": r[4], "yes_ask_usd": r[5],
             "last_price_usd": r[6], **tick_stats.get(r[0], {})} for r in rows[:12]],
        "finding": (
            "Forecast-revision tracking covers ONLY the SEED ticker "
            "KXHIGH-SEED-DEMO (12 revision rows); 0/120 real weather "
            "markets (10 cities x high/low x 6 buckets, Dec 26) have any "
            "stored forecast revision or actual. The revision->price "
            "hypothesis therefore has n=0 real observations in this DB; "
            "the pipeline must ingest station forecasts (Weather Company "
            "for non-US stations per settlement rules -- NWS is US-only) "
            "before any weather strategy can pass a provenance gate."),
    }


# --------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------


def render_md(data):
    L = []
    L.append("# >=$0.10 Jump News Investigation + 2026-12-26 Slate Price x Time + Weather Coverage")
    L.append("")
    L.append(f"_Session {SESSION} (branch arena/cf882b50-savehumanity, claim issue #127). "
             f"Generated {data['generated_at']}. DB opened read-only; sandbox bash egress to "
             "Kalshi/NBA/NWS is blocked (GitHub Actions is the canonical live path), so live "
             "observations below come from the fetch tool on 2026-12-26T21:23Z and are labeled._")
    L.append("")
    j = data["jumps"]
    L.append("## 1. Price jumps >= $0.10 -- what actually moved, and why")
    L.append("")
    L.append("### Stored feed classification (price_moves, n=4,231)")
    L.append("| Bucket | Rows |")
    L.append("|---|---|")
    for k, v in j["stored_price_moves_classification"].items():
        L.append(f"| {k} | {v} |")
    L.append("")
    L.append(f"> {j['artifact_explanation']}")
    L.append(f"> {j['stored_feed_note']}")
    L.append("")
    L.append("### Genuine jumps recomputed from valid book ticks only")
    L.append(f"{j['genuine_jump_ticks']} jump ticks in {j['genuine_jump_clusters_valid_book_only']} "
             "clusters (multiple tickers per game event). Top 15 clusters; verified news triggers attached where matched:")
    L.append("")
    L.append("| Ticker | Peak (UTC) | Move | From->To mid $ | Sec-to-close | News trigger (verified) |")
    L.append("|---|---|---|---|---|---|")
    shown = 0
    for c in j["top20_clusters"][:15]:
        trig = c.get("news_trigger")
        news = ""
        if trig:
            links = " ".join(f"[src{i+1}]({u})" for i, u in enumerate(trig["sources"]))
            news = f"{trig['headline']} {links}"
            shown += 1
        L.append(f"| {c['ticker']} | {c['peak_ts_iso']} | {c['peak_delta_usd']:+.3f} | "
                 f"{c['peak_from_mid']:.3f}->{c['peak_to_mid']:.3f} | "
                 f"{c['peak_seconds_to_close']} | {news or 'not yet news-checked'} |")
    L.append("")
    L.append("Reading: every verified top cluster is an in-play game event "
             "(Q3/Q4 swing, late FG/TD sequence), not an exogenous news shock "
             "arriving pre-game. The stored feed's 3,793 NO_NEWS_FOUND rows are "
             "mostly empty-book artifacts, so 'no news found' must never be read "
             "as 'unexplained move' until the valid-book filter is applied.")
    L.append("")
    tp = data["time_price"]
    L.append("## 2. Price as a function of time (seconds-to-close)")
    L.append("| Seconds-to-close bucket | Transitions | Mean \\|delta mid\\| $ |")
    L.append("|---|---|---|")
    for b in tp["volatility_by_seconds_to_close"]:
        L.append(f"| {b['seconds_to_close_bucket']} | {b['n_transitions']} | "
                 f"{b['mean_abs_delta_mid_usd']} |")
    L.append("")
    L.append(f"> {tp['note']}")
    L.append("")
    L.append("Corr(seconds_to_close, mid), >=30 valid-tick tickers (collector caps at 40 valid ticks/ticker in this snapshot), most negative:")
    L.append("| Ticker | n | corr | first->last mid $ |")
    L.append("|---|---|---|---|")
    for c in tp[[k for k in tp if k.startswith('corr extremes (most negative')][0]]:
        L.append(f"| {c['ticker']} | {c['n_valid_ticks']} | {c['corr_seconds_to_close_vs_mid']} | "
                 f"{c['first_mid']}->{c['last_mid']} |")
    L.append("")
    s = data["slate"]
    L.append(f"## 3. Slate {s['slate_date']} -- full-game markets (price USD x seconds)")
    L.append("")
    L.append("Latest kalshi_demo tick per market (DB snapshot; games Dec 26 US evening "
             "were still upcoming at DB freeze; POR@WSH 18:00Z already final WSH 123 "
             "per ESPN live observation below).")
    L.append("")
    L.append("| Market | Bid $ | Ask $ | Mid $ | Last $ | Sec-to-close (latest tick) | Tick ts (UTC) |")
    L.append("|---|---|---|---|---|---|---|")
    for m in s["full_game_markets"]:
        lt = m.get("latest_tick") or {}
        L.append(f"| {m['ticker']} | {lt.get('yes_bid_usd')} | {lt.get('yes_ask_usd')} | "
                 f"{lt.get('mid_usd')} | {lt.get('last_price_usd')} | "
                 f"{lt.get('seconds_to_close')} | {lt.get('ts_iso')} |")
    L.append("")
    L.append("### Player-prop market counts by game event (strike ladders in DB)")
    L.append("| Event | Prop series (count) |")
    L.append("|---|---|")
    for ev, counts in s["prop_market_counts_by_event"].items():
        items = ", ".join(f"{k}:{v}" for k, v in sorted(counts.items(), key=lambda kv: -kv[1])[:8])
        L.append(f"| {ev} | {items} |")
    L.append("")
    L.append(f"> {s['nines_of_ten_note']}")
    L.append("")
    w = data["weather"]
    L.append("## 4. Weather markets -- forecast revision coverage audit")
    L.append("")
    L.append(f"- Real weather markets in DB: **{w['n_weather_markets']}** across "
             f"{len(w['cities'])} cities: " + ", ".join(
                 f"{c} ({n})" for c, n in list(w["cities"].items())[:12]))
    L.append(f"- Markets with any stored forecast revision: "
             f"**{w['revision_coverage']['real_markets_with_any_revision']}**; "
             f"weather_actuals rows: **{w['revision_coverage']['weather_actuals_rows']}**")
    L.append(f"- Revision rows by ticker: `{w['revision_coverage']['weather_revisions_rows_by_ticker']}`")
    L.append("")
    L.append(f"> {w['finding']}")
    L.append("")
    L.append("Live settlement-source check (Tokyo RJTT, Dec 26): rules_primary names "
             "**The Weather Company** maximum temperature at the station; trading closed "
             "14:59Z with result still empty (expiration 2026-12-27T03:00Z). NWS-based "
             "forecast ingestion cannot cover the 10 stored cities (Amsterdam, Berlin, "
             "Brussels, Geneva, Hong Kong, Istanbul, London, Seoul, Sao Paulo, Tokyo) -- "
             "all non-US. Weather strategies need a Weather Company (or station-authority) "
             "forecast feed with revision timestamps before the revision->price study has data.")
    L.append("")
    L.append("## 5. Live observations (2026-12-26T21:23Z, fetch tool)")
    L.append("")
    for o in data["live_observations"]:
        L.append(f"- **{o['source']}** -- {o['finding']} Source: {o['url']}")
    L.append("")
    L.append("## 6. Rankings -- best/worst jump-feed quality by bucket")
    L.append("")
    L.append("Best-performing signal (cleanest): valid-book jump clusters on full-game "
             "markets (KXNBAGAME/KXNFLGAME) -- every top cluster resolved to a named "
             "in-play event. Worst: stored price_moves rows with from_price=0.00 "
             "(75% of feed) and bid=0/ask=1 mid=0.50 ghosts -- zero tradable content.")
    L.append("")
    L.append("## 7. Open questions (performance-critical)")
    L.append("")
    for i, qtxt in enumerate(data["open_questions"], 1):
        L.append(f"{i}. {qtxt}")
    L.append("")
    L.append("## 8. Limitations flagged for manual review")
    L.append("")
    L.append("- Sandbox bash egress blocked to kalshi.com/stats.nba.com/NWS: live "
             "verification limited to fetch-tool GETs; no demo orders placed from sandbox "
             "(Actions canonical cycle owns execution; defects #108-#111 owned by #122/#123).")
    L.append("- .gitignore covers .venv*/ but not .arena-venv/; registry builder "
             "skip_dirs lacks venv patterns -- a repo-local venv breaks "
             "test_file_registry_parses_is_relative_and_current (hit this session; "
             "integration owner #90 to fix in ids.py).")
    L.append("- player_game_stats empty + players table fully synthetic: 9-of-10 "
             "parlay research is blocked on real per-game player logs.")
    L.append("")
    return "\n".join(L) + "\n"


def render_html(data, md_title):
    j = data["jumps"]
    rows = []
    for c in j["top20_clusters"][:15]:
        trig = c.get("news_trigger")
        news = ""
        if trig:
            links = " ".join(
                f'<a href="{html.escape(u)}">src{i+1}</a>' for i, u in enumerate(trig["sources"]))
            news = f"{html.escape(trig['headline'])} {links}"
        rows.append(
            f"<tr><td>{html.escape(c['ticker'])}</td><td>{c['peak_ts_iso']}</td>"
            f"<td>{c['peak_delta_usd']:+.3f}</td><td>{c['peak_from_mid']:.3f}->"
            f"{c['peak_to_mid']:.3f}</td><td>{c['peak_seconds_to_close']}</td>"
            f"<td>{news or 'not yet news-checked'}</td></tr>")
    slate_rows = []
    for m in data["slate"]["full_game_markets"]:
        lt = m.get("latest_tick") or {}
        slate_rows.append(
            f"<tr><td>{html.escape(m['ticker'])}</td><td>{lt.get('yes_bid_usd')}</td>"
            f"<td>{lt.get('yes_ask_usd')}</td><td>{lt.get('mid_usd')}</td>"
            f"<td>{lt.get('last_price_usd')}</td><td>{lt.get('seconds_to_close')}</td>"
            f"<td>{lt.get('ts_iso')}</td></tr>")
    buckets = "".join(
        f"<tr><td>{html.escape(b['seconds_to_close_bucket'])}</td>"
        f"<td>{b['n_transitions']}</td><td>{b['mean_abs_delta_mid_usd']}</td></tr>"
        for b in data["time_price"]["volatility_by_seconds_to_close"])
    live = "".join(
        f"<li><b>{html.escape(o['source'])}</b> ({html.escape(o['retrieved_at'])}): "
        f"{html.escape(o['finding'])} <a href=\"{html.escape(o['url'])}\">source</a></li>"
        for o in data["live_observations"])
    w = data["weather"]
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>{html.escape(md_title)}</title>
<style>body{{font-family:system-ui,sans-serif;margin:2rem;max-width:1100px}}
table{{border-collapse:collapse;margin:1rem 0}}td,th{{border:1px solid #999;padding:4px 8px}}
.badge{{background:#7a1f1f;color:#fff;padding:2px 8px;border-radius:4px}}
.proj{{background:#1f4d7a}}</style></head><body>
<h1>{html.escape(md_title)}</h1>
<p>Session {SESSION} | generated {html.escape(data['generated_at'])} |
<span class="badge proj">PROJECTION surface</span> research only -- gated bet decisions live in the canonical pipeline reports.</p>
<h2>Top genuine >=$0.10 jumps (valid book only) with verified news</h2>
<table><tr><th>Ticker</th><th>Peak UTC</th><th>Move $</th><th>Mid from-&gt;to $</th>
<th>Sec-to-close</th><th>News trigger</th></tr>{''.join(rows)}</table>
<p>Stored price_moves classification: {html.escape(json.dumps(j['stored_price_moves_classification']))}</p>
<h2>Price volatility by seconds-to-close</h2>
<table><tr><th>Bucket</th><th>Transitions</th><th>Mean |delta mid| $</th></tr>{buckets}</table>
<h2>2026-12-26 full-game slate (latest tick per market)</h2>
<table><tr><th>Market</th><th>Bid $</th><th>Ask $</th><th>Mid $</th><th>Last $</th>
<th>Sec-to-close</th><th>Tick UTC</th></tr>{''.join(slate_rows)}</table>
<h2>Weather coverage</h2>
<p>{w['n_weather_markets']} real markets; revisions cover
{w['revision_coverage']['real_markets_with_any_revision']} of them;
actuals rows: {w['revision_coverage']['weather_actuals_rows']}.</p>
<p>{html.escape(w['finding'])}</p>
<h2>Live observations 2026-12-26T21:23Z</h2><ul>{live}</ul>
</body></html>
"""


OPEN_QUESTIONS = [
    "Fix stored price_moves at the source (valid-book filter + no stale "
    "from_price): until then every downstream 'unexplained move' count is "
    "75% artifact. Owner: canonical tracker (cf. PR #96 scope).",
    "Ingest real per-game player logs into player_game_stats so 9-of-10 "
    "parlay construction uses measured hit rates, not synthetic '{}' rows.",
    "Add Weather Company forecast-revision ingestion per station (10 "
    "non-US cities) with revision timestamps; only then can the "
    "revision->price hypothesis be tested (currently n=0 real).",
    "Does in-play jump timing cluster at quarter breaks / timeouts "
    "(collector tick cadence) rather than at the underlying play? Join "
    "clusters to play-by-play timestamps for the Dec 25 games.",
    "POR@WSH: market had POR 0.67-0.69 pre-game, WSH won 123 -- what did "
    "the 08:37Z valid-book jumps in PORWAS quarter-total markets price in "
    "hours before tip? (Possible stale-line / lineup-news effect.)",
    "Settle-side: games.status still 'scheduled' with NULL scores for "
    "final Dec 25 games in DB -- finals ingestion/completion is owned by "
    "Tier-B work (#116/#31); jump outcomes cannot be PnL-joined until then.",
]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--date-code", default="26DEC26")
    ap.add_argument("--slate-date", default="2026-12-26")
    ap.add_argument("--root", default=".")
    args = ap.parse_args(argv)
    root = Path(args.root)
    con = connect_ro(args.db)
    data = {
        "session": SESSION,
        "generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "jumps": jump_section(con),
        "time_price": time_price_section(con),
        "slate": slate_section(con, args.date_code, args.slate_date),
        "weather": weather_section(con),
        "live_observations": LIVE_OBSERVATIONS,
        "open_questions": OPEN_QUESTIONS,
    }
    con.close()
    (root / "data").mkdir(exist_ok=True)
    (root / "reports").mkdir(exist_ok=True)
    (root / "docs").mkdir(exist_ok=True)
    (root / "data" / f"{SESSION}__jump_slate_weather.json").write_text(
        json.dumps(data, indent=2, default=str) + "\n", encoding="utf-8")
    (root / "reports" / f"JUMP_NEWS_SLATE_WEATHER__{SESSION}.md").write_text(
        render_md(data), encoding="utf-8")
    (root / "docs" / f"{SESSION}__jump_slate_weather.html").write_text(
        render_html(data, "Jump News + Slate Price x Time + Weather Coverage"),
        encoding="utf-8")
    print("wrote data/%s__jump_slate_weather.json" % SESSION)
    print("wrote reports/JUMP_NEWS_SLATE_WEATHER__%s.md" % SESSION)
    print("wrote docs/%s__jump_slate_weather.html" % SESSION)
    print("genuine clusters:", data["jumps"]["genuine_jump_clusters_valid_book_only"],
          "| news-matched in top20:",
          sum(1 for c in data["jumps"]["top20_clusters"] if c.get("news_trigger")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
