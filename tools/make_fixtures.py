"""Generate the offline fixture slate (SYNTHETIC — labelled as such).

Why fixtures exist: the sandbox has no egress to nba.com / kalshi.co, so the
pipeline must be provable end-to-end without pretending those numbers are
official. Every fixture file carries _meta.status="SYNTHETIC_FIXTURE" and a
source_url naming the official endpoint that must replace it. The pipeline
surfaces that status in the dashboard's Flagged-for-Review section.

Run: python3 -m tools.make_fixtures
"""
from __future__ import annotations
import json, random
from datetime import date, timedelta
from pathlib import Path

OUT = Path("data/sample")
META = {"status": "SYNTHETIC_FIXTURE",
        "warning": "Generated placeholder values for pipeline validation. "
                   "NOT official statistics. Replace with the official feed "
                   "named in source_url before drawing any conclusion.",
        "generated_by": "tools/make_fixtures.py"}

TEAMS = {
    # team: (off_rating, def_rating, pace, base_pts, sd, wins, losses)
    "BOS": (118.4, 110.9, 99.1, 116.3, 9.1, 21, 8),
    "NYK": (115.1, 112.4, 97.4, 112.8, 8.4, 18, 11),
    "LAL": (113.6, 114.8, 100.6, 111.9, 9.6, 15, 14),
    "GSW": (114.8, 112.9, 101.9, 113.4, 10.2, 16, 13),
    "MIA": (110.9, 111.6, 96.8, 108.7, 8.8, 14, 15),
    "PHI": (111.7, 113.2, 98.9, 109.5, 9.3, 12, 17),
    "OKC": (119.8, 106.4, 100.4, 118.1, 8.0, 24, 5),
    "MIN": (113.2, 109.8, 97.1, 111.6, 8.6, 17, 12),
    "DEN": (117.9, 112.1, 96.5, 115.9, 9.0, 19, 10),
    "SAS": (112.4, 115.6, 101.2, 110.8, 10.4, 11, 18),
}
TODAY = date(2026, 12, 25)
SLATE = [("BOS", "MIA"), ("LAL", "PHI"), ("OKC", "MIN"), ("GSW", "DEN"), ("NYK", "SAS")]

def make_teams(rng):
    out = {}
    for t, (o, d, p, base, sd, w, l) in TEAMS.items():
        n = 12
        pf = [round(base + rng.gauss(0, sd), 1) for _ in range(n)]
        pa = [round(base - (o - d) * (p / 100) + rng.gauss(0, sd), 1) for _ in range(n)]
        out[t] = {"team": t, "league": "NBA", "off_rating": o, "def_rating": d,
                  "pace": p, "pts_for": pf, "pts_against": pa,
                  "wins": w, "losses": l, "games_played": w + l,
                  "source_url": "https://www.nba.com/stats/teams/boxscores-traditional",
                  "_meta": META}
    return out

def make_schedule(rng):
    games = []
    # 14 prior days of games so rest/B2B/travel logic has material
    for d in range(14, 0, -1):
        day = (TODAY - timedelta(days=d)).isoformat()
        if d % 3 == 0:   # some teams on a back-to-back
            pairing = SLATE[(d // 3) % len(SLATE)]
        else:
            pairing = SLATE[d % len(SLATE)]
        h, a = pairing
        hs = int(rng.gauss(112, 12)); as_ = int(rng.gauss(110, 12))
        games.append({"date": day, "home": h, "away": a,
                      "home_score": hs, "away_score": as_,
                      "quarters": {"h": [hs // 4] * 3 + [hs - 3 * (hs // 4)],
                                   "a": [as_ // 4] * 3 + [as_ - 3 * (as_ // 4)]},
                      "status": "final", "venue": h,
                      "tip_utc": f"{day}T00:00:00Z", "_meta": META})
    for h, a in SLATE:
        games.append({"date": TODAY.isoformat(), "home": h, "away": a,
                      "home_score": None, "away_score": None, "quarters": {},
                      "status": "scheduled", "venue": h,
                      "tip_utc": f"{TODAY.isoformat()}T23:00:00Z",
                      "source_url": "https://official.nba.com/nba-injury-report-2025-26-season/",
                      "_meta": META})
    return games

PLAYERS = [("Jayson Tatum", "BOS", 27.4, 4.8), ("Jaylen Brown", "BOS", 23.1, 5.1),
           ("Jalen Brunson", "NYK", 26.2, 5.4), ("Karl-Anthony Towns", "NYK", 21.7, 6.0),
           ("Luka Doncic", "LAL", 29.1, 6.2), ("LeBron James", "LAL", 24.6, 5.9),
           ("Stephen Curry", "GSW", 27.8, 5.7), ("Jimmy Butler", "GSW", 20.4, 5.2),
           ("Shai Gilgeous-Alexander", "OKC", 31.2, 5.0), ("Jalen Williams", "OKC", 21.9, 4.9),
           ("Anthony Edwards", "MIN", 26.8, 5.5), ("Julius Randle", "MIN", 20.1, 5.3),
           ("Nikola Jokic", "DEN", 28.9, 5.4), ("Jamal Murray", "DEN", 21.3, 5.6),
           ("Victor Wembanyama", "SAS", 24.7, 6.1), ("De'Aaron Fox", "SAS", 22.4, 5.2),
           ("Tyrese Maxey", "PHI", 26.3, 5.0), ("Paul George", "PHI", 19.8, 5.8),
           ("Tyler Herro", "MIA", 22.9, 5.3), ("Bam Adebayo", "MIA", 18.6, 5.4)]

def make_props(rng):
    out = []
    for name, team, avg, sd in PLAYERS:
        games = [round(rng.gauss(avg, sd), 1) for _ in range(10)]
        # three of the twenty players clear line in 9 of last 10 by construction
        line = round(avg - 1.5, 1)
        if name in ("Shai Gilgeous-Alexander", "Nikola Jokic", "Luka Doncic"):
            games = [round(line + abs(rng.gauss(3.0, 2.0)), 1) for _ in range(10)]
        out.append({"player": name, "team": team, "market": "points", "line": line,
                    "last10": games,
                    "source_url": "https://www.nba.com/stats/players/boxscores",
                    "_meta": META})
    return out

def make_markets(rng):
    mk = []
    for h, a in SLATE:
        fair = round(rng.uniform(0.35, 0.72), 2)
        # deliberately push a couple of markets away from fair so gates have edge
        px = fair if rng.random() > 0.4 else round(min(0.92, max(0.08, fair + rng.choice([-0.09, -0.06, 0.07]))), 2)
        mk.append({"ticker": f"KXNBAGAME-26DEC25{h}{a}-{h}", "league": "NBA",
                   "event_id": f"{a}@{h}", "event_label": f"{a} @ {h}",
                   "home": h, "away": a, "home_price": px,
                   "spread_cents": int(rng.choice([2, 3, 4, 6, 12])),
                   "volume": int(rng.choice([0, 40, 120, 800, 2500])),
                   "market_type": "moneyline",
                   "source_url": "https://docs.kalshi.com/api-reference/market/get-markets",
                   "settlement_source": "Kalshi market rules (official final score)",
                   "_meta": META})
    return mk

def make_weather(rng):
    return [
        {"market": "KXHIGHNY-26DEC25-T40", "station": "NYC Central Park",
         "forecast": 41, "revision_delta": 2.5, "ensemble_spread": 2.1,
         "price": 58, "prob": 0.64, "volume": 320,
         "unexpected_events_modelled": True,
         "unexpected_events": "wind advisory, lake-effect band",
         "settlement_source": "https://www.weather.gov/okx/ (Central Park obs)",
         "_meta": META},
        {"market": "KXHIGHCHI-26DEC25-T32", "station": "Chicago O'Hare",
         "forecast": 30, "revision_delta": -1.5, "ensemble_spread": 3.6,
         "price": 44, "prob": 0.51, "volume": 90,
         "unexpected_events_modelled": False, "unexpected_events": "none modelled",
         "settlement_source": "https://www.weather.gov/lot/ (O'Hare obs)", "_meta": META},
    ]

def make_series(rng):
    """Hourly price series for live/time×price tracking (24h, synthetic)."""
    series = {}
    specs = {
        "KXBTC-26DEC25-T100000": ("Crypto · BTC above $100k", "crypto", 47.0, 0.05, 0.7, 14, 11.0),
        "KXHIGHNY-26DEC25-T40": ("Weather · NYC high ≥ 40F", "weather", 58.0, 0.02, 0.6, None, 0.0),
        "KXNBAGAME-26DEC25BOSMIA-BOS": ("NBA · BOS vs MIA", "sports", 63.0, -0.03, 0.5, 18, -9.0),
        "KXINXU-26DEC25-T6800": ("Finance · S&P above 6800", "finance", 41.0, 0.04, 0.8, None, 0.0),
        "KXETHMAXY-26DEC25-T4200": ("Crypto perp · ETH max > $4.2k", "perps", 36.0, 0.01, 0.9, 7, 12.0),
    }
    t0 = 1766620800  # 2026-12-25T00:00:00Z
    for ticker, (title, cat, seed, drift, noise, jump_at, jump) in specs.items():
        px = seed
        obs = []
        for h in range(24):
            px = min(99.0, max(1.0, px + drift + rng.gauss(0, noise)))
            if jump_at is not None and h == jump_at:
                px = min(99.0, max(1.0, px + jump))
            obs.append([t0 + h * 3600, round(px, 2), int(rng.choice([0, 5, 20, 80]))])
        series[ticker] = {"title": title, "category": cat, "observations": obs,
                          "_meta": META}
    return series

def main():
    rng = random.Random(42)
    OUT.mkdir(parents=True, exist_ok=True)
    files = {
        "teams-nba-synthetic.json": make_teams(rng),
        "schedule-nba-synthetic.json": make_schedule(rng),
        "props-nba-synthetic.json": make_props(rng),
        "markets-synthetic.json": make_markets(rng),
        "weather-synthetic.json": make_weather(rng),
        "series-synthetic.json": make_series(rng),
    }
    for name, obj in files.items():
        (OUT / name).write_text(json.dumps(obj, indent=2))
        print(f"wrote data/sample/{name}")

if __name__ == "__main__":
    main()
