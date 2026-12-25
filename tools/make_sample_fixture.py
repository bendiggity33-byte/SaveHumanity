# file-uid: 751c390ffce61c5b (over content excluding this line; see FILE_IDENTIFIERS.json)
"""Generate data/fixtures/sample_slate.json — a BUNDLED SAMPLE (not official data).

Purpose: let the full pipeline (estimators, simulation, gates, journal,
ledger, reports, dashboard) run and be tested offline with zero network.
Every downstream artifact inherits this provenance and the BET surface stays
empty in sample mode. Live GitHub Actions runs replace this file's contents
via sports_data adapters with fetched official data.
Deterministic: seeded RNG; quarter scores always sum to finals.
"""
import json
import random
import time
from pathlib import Path

rng = random.Random(20261225)

def quarters(total, n=4):
    cuts = sorted(rng.randint(0, total) for _ in range(n - 1))
    parts, prev = [], 0
    for c in cuts + [total]:
        parts.append(c - prev); prev = c
    return parts

TEAM_POOL = ["New York Sample", "Boston Sample", "Los Angeles Sample",
             "Dallas Sample", "Buffalo Sample", "Kansas City Sample"]

def history(league, n, home_edge):
    # Latent-strength generation (NO leakage): pregame/market probs are set
    # BEFORE the outcome is drawn; scores are then made consistent with it.
    rows = []
    import datetime as dt
    d0 = dt.date(2026, 10, 20)
    strength = {t: rng.gauss(0, 4.5) for t in TEAM_POOL}  # points vs average team
    for i in range(n):
        home = TEAM_POOL[rng.randrange(len(TEAM_POOL))]
        away = TEAM_POOL[rng.randrange(len(TEAM_POOL))]
        if away == home:
            away = TEAM_POOL[(TEAM_POOL.index(home) + 1) % len(TEAM_POOL)]
        true_margin = strength[home] - strength[away] + home_edge
        p_true = 1 / (1 + 2.718281828 ** (-true_margin / 13.5))
        home_win = rng.random() < p_true
        margin = max(1, int(abs(rng.gauss(11, 9)))) * (1 if home_win else -1)
        base = 112 if league == "NBA" else 24
        hs = int(base + margin / 2 + (2 if league == "NBA" else 0)); as_ = int(base - margin / 2)
        if (hs > as_) != home_win:
            hs, as_ = as_ + 1, as_
        rows.append({
            "date": str(d0 + dt.timedelta(days=i * 2)), "league": league,
            "home_team": home, "away_team": away,
            "home_score": hs, "away_score": as_,
            "home_quarter_scores": quarters(hs), "away_quarter_scores": quarters(as_),
            "status": "FINAL",
            "home_win_prob_pregame": round(min(0.97, max(0.03, p_true + rng.gauss(0, 0.05))), 4),
            "market_home_prob": round(min(0.97, max(0.03, p_true + rng.gauss(0, 0.035) - 0.005)), 4),
        })
    return rows

def logs(mean, sd, n=10, seed=None):
    r = random.Random(seed)
    return [round(max(0, r.gauss(mean, sd)), 1) for _ in range(n)]

def game(key, league, cat, ticker, tip, home, away, market, props):
    return {"event_key": key, "league": league, "category": cat, "market_ticker": ticker,
            "tip_iso": tip, "home": home, "away": away, "market": market, "player_props": props}

def team(name, code, off, dfn, pace, gp, injuries, sched):
    return {"name": name, "code": code, "off_rating": off, "def_rating": dfn, "pace": pace,
            "games_played": gp, "injuries": injuries, "schedule_dates": sched}

sched_recent = ["2026-12-20", "2026-12-22", "2026-12-23", "2026-12-26"]  # back-to-back-ish for home in game 1
sched_ok = ["2026-12-19", "2026-12-21", "2026-12-24", "2026-12-26"]

games = [
    game("NBA|2026-12-26|BOS@NYK", "NBA", "sports", "KXN_MESSAGESAMPLE",
         "2026-12-26T19:30:00Z",
         team("New York Sample", "NYK", 118.2, 110.4, 99.1, 31,
              [{"player": "Wing Beta", "status": "Questionable", "minutes_share": 0.22, "usage_share": 0.18}],
              sched_recent),
         team("Boston Sample", "BOS", 121.0, 108.9, 100.4, 31, [], sched_ok),
         {"home_price_usd": 0.47, "spread_usd": 0.03, "volume": 4200, "line_move_minutes_ago": 55},
         [
             {"player": "Guard Alpha", "team": "BOS", "line": 24.5, "prop": "points",
              "season_avg": 27.2, "season_minutes": 34.0, "minutes": 35.0,
              "last10_values": [31, 27, 29, 26, 30, 25, 28, 33, 26, 29],  # 10/10 over
              "prop_market_price_usd": 0.58},
             {"player": "Forward Gamma", "team": "BOS", "line": 8.5, "prop": "rebounds",
              "season_avg": 9.8, "season_minutes": 33.0, "minutes": 33.0,
              "last10_values": [11, 9, 12, 10, 9, 11, 8, 10, 12, 9],  # 9/10 over 8.5
              "prop_market_price_usd": 0.61},
             {"player": "Wing Beta", "team": "NYK", "line": 18.5, "prop": "points",
              "season_avg": 19.4, "season_minutes": 32.0, "minutes": 19.0,  # questionable -> limited
              "last10_values": [21, 17, 23, 19, 20, 25, 18, 22, 19, 24],
              "prop_market_price_usd": 0.55},
         ]),
    game("NBA|2026-12-26|DAL@LAL", "NBA", "sports", "KXN_MESSAGESAMPLE2",
         "2026-12-26T22:00:00Z",
         team("Los Angeles Sample", "LAL", 116.5, 112.1, 101.2, 30, [], sched_ok),
         team("Dallas Sample", "DAL", 119.8, 113.0, 100.8, 30,
              [{"player": "Star Delta", "status": "Out", "minutes_share": 0.30, "usage_share": 0.29}],
              sched_ok),
         {"home_price_usd": 0.62, "spread_usd": 0.04, "volume": 2800, "line_move_minutes_ago": 240},
         [
             {"player": "Star Delta", "team": "DAL", "line": 28.5, "prop": "points",
              "season_avg": 30.1, "season_minutes": 36.0, "minutes": 0.0,
              "last10_values": [32, 29, 35, 27, 31, 30, 33, 28, 34, 30],
              "prop_market_price_usd": 0.60},
             {"player": "Guard Epsilon", "team": "LAL", "line": 21.5, "prop": "points",
              "season_avg": 23.0, "season_minutes": 34.0, "minutes": 36.0,
              "usage_bump": 0.10,
              "last10_values": [24, 22, 26, 20, 23, 25, 22, 24, 21, 23],
              "prop_market_price_usd": 0.57},
         ]),
    game("NFL|2026-12-27|KC@BUF-sample", "NFL", "sports", "KXNFLSAMPLE",
         "2026-12-27T18:00:00Z",
         team("Buffalo Sample", "BUF", 27.4, 21.8, 100, 15, [], sched_ok),
         team("Kansas City Sample", "KC", 26.1, 20.9, 100, 15, [], sched_ok),
         {"home_price_usd": 0.55, "spread_usd": 0.03, "volume": 9500, "line_move_minutes_ago": 120},
         []),
]

hist = history("NBA", 40, 2.8) + history("NFL", 34, 2.1)

now = int(time.time())
def ticks(ticker, start_price, steps):
    out, p, t = [], start_price, int((__import__("datetime").datetime(2026, 12, 25, 12, 0, 0)).timestamp())
    for i, dp in enumerate(steps):
        p = round(max(0.01, min(0.99, p + dp)), 4)
        out.append({"ticker": ticker, "ts_epoch_sec": t + i * 300, "price_usd": p,
                    "ts_iso": __import__("datetime").datetime.utcfromtimestamp(t + i * 300).strftime("%Y-%m-%dT%H:%M:%SZ")})
    return out

fixture = {
    "provenance_class": "BUNDLED_SAMPLE_NOT_OFFICIAL",
    "note": "Illustrative sample for offline verification. NOT official statistics, NOT live market prices.",
    "historical_results": hist,
    "games": games,
    "weather_markets": [{
        "ticker": "KXHIGHNY-26DEC26-T55", "series": "KXHIGHNY", "station": "CLINYC (Central Park) — VERIFY IN LIVE RULES",
        "strike_F": 55, "strike_kind": "above", "market_price_usd": 0.44, "forecast_sd_F": 3.2,
        "tip_iso": "2026-12-26T05:00:00Z",
        "forecast_revisions": [
            {"ts_epoch": 1766664000, "forecast_high_F": 52},
            {"ts_epoch": 1766671200, "forecast_high_F": 54},
            {"ts_epoch": 1766678400, "forecast_high_F": 57},
            {"ts_epoch": 1766685600, "forecast_high_F": 58},
        ],
    }],
    "tracked_series": [
        {"ticker": "SAMPLE-PRICE-SERIES-A", "close_epoch_sec": 1766793600,
         "ticks": ticks("SAMPLE-PRICE-SERIES-A", 0.50, [0.01, 0.02, -0.01, 0.03, 0.12, 0.02, -0.04, 0.01, 0.02, -0.02])},
        {"ticker": "KXHIGHNY-26DEC26-T55", "close_epoch_sec": 1766793600,
         "ticks": ticks("KXHIGHNY-26DEC26-T55", 0.40, [0.02, 0.03, 0.05, 0.04, 0.02, -0.01, 0.02, 0.03])},
    ],
    "arena_travel_note": "Travel uses data/arena_coordinates.csv for real team codes when present.",
}

p = Path("data/fixtures/sample_slate.json")
p.parent.mkdir(parents=True, exist_ok=True)
p.write_text(json.dumps(fixture, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print("wrote", p, "hist", len(hist), "games", len(games))
