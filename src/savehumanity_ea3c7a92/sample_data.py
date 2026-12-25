"""Deterministic SYNTHETIC sample universe for offline verification/training.
Every row produced here is labelled SYNTHETIC_DEMO_ONLY. It is NOT official
NBA/NFL/NCAA data and must never be presented as verified. It exists so the
full pipeline (estimators -> gates -> ledger -> settlement -> reports ->
dashboard) can be tested end-to-end in a sandbox with no network/secrets.
Live/official modes replace this with fetched data carrying provenance."""
from __future__ import annotations
import random
from .simulation import TeamSeason, InjuryImpact

def sample_teams():
    rng = random.Random(11)
    def days(n_games, spacing=2):
        out=[]; d=0
        for _ in range(n_games): out.append(d); d += spacing + rng.choice([0,1,1,2])
        return out
    bb = [
        TeamSeason("SYN-BOS", 6.2, 118.1, 110.4, 99.5, 41, 58, days(59), 42.366, -71.062, 40.75, -73.99),
        TeamSeason("SYN-NYK", 3.1, 115.9, 112.0, 97.8, 38, 58, days(59), 40.75, -73.99, 42.366, -71.062),
        TeamSeason("SYN-DEN", 5.4, 117.2, 111.0, 98.9, 40, 58, days(59), 39.75, -104.99, 34.05, -118.24),
        TeamSeason("SYN-LAL", -1.8, 113.5, 115.2, 99.1, 30, 58, days(59), 34.05, -118.24, 39.75, -104.99),
        TeamSeason("SYN-OKC", 8.0, 116.8, 106.9, 98.2, 45, 58, days(59), 35.47, -97.52, 32.78, -96.80),
        TeamSeason("SYN-DAL", 0.9, 114.8, 114.1, 98.4, 33, 58, days(59), 32.78, -96.80, 35.47, -97.52),
    ]
    fb = [
        TeamSeason("SYN-KC", 6.5, 28.1, 21.4, 62, 11, 14, [i*7 for i in range(15)], 39.05, -94.52, 39.9, -75.16),
        TeamSeason("SYN-PHI", 2.0, 25.4, 23.0, 63, 9, 14, [i*7+1 for i in range(15)], 39.9, -75.16, 39.05, -94.52),
        TeamSeason("SYN-BUF", 5.0, 27.8, 22.1, 64, 10, 14, [i*7+2 for i in range(15)], 42.77, -78.79, 25.79, -80.22),
        TeamSeason("SYN-MIA", -0.5, 22.9, 24.2, 61, 7, 14, [i*7+3 for i in range(15)], 25.79, -80.22, 42.77, -78.79),
    ]
    return bb, fb

def sample_games():
    # (home, away, sport, sigma, home_win_rate_measured_league, market_p_home, spread, volume, event_type, synthetic_final_home_score, away)
    return [
        ("SYN-BOS","SYN-NYK","basketball",12.0,0.585,0.62,0.03,4200,"NBA_full_game",118,110),
        ("SYN-DEN","SYN-LAL","basketball",12.0,0.585,0.66,0.09,3100,"NBA_full_game",112,115),
        ("SYN-OKC","SYN-DAL","basketball",12.0,0.585,0.74,0.02,5200,"NBA_full_game",121,104),
        ("SYN-KC","SYN-PHI","football",13.5,0.545,0.58,0.03,6800,"NFL_full_game",27,24),
        ("SYN-BUF","SYN-MIA","football",13.5,0.545,0.63,0.12,2400,"NFL_full_game",24,31),
        ("SYN-NYK","SYN-BOS","basketball",12.0,0.585,0.41,0.04,3900,"NBA_full_game",103,109),
    ]

def sample_player_props():
    # last10 + career, clearly synthetic
    return [
        {"player":"SYN-STAR-A","team":"SYN-BOS","stat":"PTS","line":27.5,
         "last10":[31,29,29,33,28,30,24,32,29,28], "career":[26.1,25.4,24.8,23.9,22.7,21.5]*6,
         "market_p_over":0.58, "event_type":"NBA_player_prop"},
        {"player":"SYN-WING-B","team":"SYN-BOS","stat":"REB","line":7.5,
         "last10":[9,8,10,7,9,11,8,9,10,8], "career":[7.9,8.2,7.6,8.0,7.4]*7,
         "market_p_over":0.55, "event_type":"NBA_player_prop"},
        {"player":"SYN-GUARD-C","team":"SYN-DEN","stat":"PTS","line":24.5,
         "last10":[22,20,27,19,23,21,26,18,22,24], "career":[22.8,21.9,20.5]*12,
         "market_p_over":0.47, "event_type":"NBA_player_prop"},
        {"player":"SYN-QB-D","team":"SYN-KC","stat":"PASSYDSPROT","line":249.5,
         "last10":[281,244,301,267,229,288,255,276,240,292], "career":[262,251,248,259,243]*7,
         "market_p_over":0.60, "event_type":"NFL_player_prop"},
    ]

def sample_price_ticks():
    rng = random.Random(5); ticks=[]
    series = [("SYN-KXNBAGAME-BOSNYK",0.52,86400),("SYN-KXHIGHNY-REALWEATHER",0.45,43200),("SYN-KXBTCD",0.50,3600)]
    for ticker, start, total in series:
        p = start
        for i in range(25):
            p = min(0.97, max(0.03, p + rng.choice([-0.03,-0.01,0,0.01,0.02])))
            sec_left = total - i*(total//25)
            t = {"ticker":ticker,"ts_utc":f"2026-12-25T{i:02d}:00:00Z","seconds_to_close":sec_left,"price_usd":round(p,4)}
            if ticker.endswith("BOSNYK") and i==12:
                # inject a >=0.10 sharp move with a placeholder news field (flagged, not invented)
                t["price_usd"]=round(p+0.12,4); p=t["price_usd"]
            ticks.append(t)
    return ticks

def sample_weather():
    forecasts = [
        {"event_ticker":"SYN-KXHIGHNY-2026-12-25","issued_at_utc":"2026-12-24T12:00:00Z","forecast_high_f":38,"market_price_usd":0.30},
        {"event_ticker":"SYN-KXHIGHNY-2026-12-25","issued_at_utc":"2026-12-24T18:00:00Z","forecast_high_f":41,"market_price_usd":0.44},
        {"event_ticker":"SYN-KXHIGHNY-2026-12-25","issued_at_utc":"2026-12-25T06:00:00Z","forecast_high_f":44,"market_price_usd":0.61},
        {"event_ticker":"SYN-KXHIGHNY-2026-12-25","issued_at_utc":"2026-12-25T12:00:00Z","forecast_high_f":43,"market_price_usd":0.58},
        {"event_ticker":"SYN-KXHIGHCHI-2026-12-25","issued_at_utc":"2026-12-24T12:00:00Z","forecast_high_f":30,"market_price_usd":0.35},
        {"event_ticker":"SYN-KXHIGHCHI-2026-12-25","issued_at_utc":"2026-12-25T06:00:00Z","forecast_high_f":29,"market_price_usd":0.38},
        {"event_ticker":"SYN-KXHIGHCHI-2026-12-25","issued_at_utc":"2026-12-25T12:00:00Z","forecast_high_f":34,"market_price_usd":0.52},
    ]
    actuals = {"SYN-KXHIGHNY-2026-12-25":45, "SYN-KXHIGHCHI-2026-12-25":33}
    return forecasts, actuals

def sample_injury_scenario():
    return {"healthy": [], "star_out": [InjuryImpact("SYN-STAR-A", ppg=18.0, usage_share=0.28, minutes_share=0.0)]}
