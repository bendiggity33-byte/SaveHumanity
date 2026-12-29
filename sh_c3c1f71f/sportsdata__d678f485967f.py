"""sportsdata — official-source collectors + deterministic offline fixtures.

Live collectors (run inside GitHub Actions where egress is open):
  espn_scoreboard(league, date)   site.api.espn.com  (secondary provider)
  nba_team_stats()                stats.nba.com      (official league feed)
  nws_point_forecast(lat, lon)    api.weather.gov    (official US weather)
  espn_injuries(league)           site.api.espn.com  (secondary provider)

Every fetch records provenance (SourceRecord) with trust level and status;
failures are logged to audit and the pipeline continues with whatever is
fresh. The sandbox cannot reach any of these hosts (LIM-SPORTS-EGRESS), so
`seed_fixtures()` provides a fully deterministic synthetic universe (labeled
status=fixture everywhere) that exercises the identical downstream code.
"""
from __future__ import annotations

import json
import os
import random
import time
from typing import Any, Callable, Dict, List, Optional, Tuple

from . import audit, uids
from .model_core import GameResult, InjuryReport, InjuryStatus, PlayerGame, SlateGame, SourceRecord

PKG_DIR = os.path.dirname(os.path.abspath(__file__))
FIXTURES_DIR = os.path.join(PKG_DIR, "data", "fixtures")
GENERATED_DIR = os.path.join(PKG_DIR, "data", "generated")

OFFICIAL_SOURCES: Dict[str, Dict[str, str]] = {
    "espn-scoreboard": {
        "url": "https://site.api.espn.com/apis/site/v2/sports/{sport_path}/scoreboard",
        "trust": "secondary-provider",
        "what": "NBA/NFL/NCAAF/NCAAM/NCAAW schedules, scores, quarter scores",
    },
    "nba-stats": {
        "url": "https://stats.nba.com/stats/leaguedashteamstats",
        "trust": "official-league",
        "what": "NBA team offensive/defensive ratings and pace",
    },
    "nws-point-forecast": {
        "url": "https://api.weather.gov/points/{lat},{lon}",
        "trust": "official-weather",
        "what": "NWS gridpoint forecasts for Kalshi weather cities",
    },
    "nws-observations": {
        "url": "https://api.weather.gov/stations/{station}/observations",
        "trust": "official-weather",
        "what": "observed temperatures for forecast verification",
    },
    "espn-injuries": {
        "url": "https://site.api.espn.com/apis/site/v2/sports/{sport_path}/injuries",
        "trust": "secondary-provider",
        "what": "injury statuses per team (official league PDFs linked for review)",
    },
    "kalshi-demo": {
        "url": "https://external-api-read.demo.kalshi.co/trade-api/v2",
        "trust": "exchange",
        "what": "market catalog and order-book reads; demo execution uses the trading host",
    },
}

LEAGUE_SPORT_PATHS = {
    "NBA": "basketball/nba",
    "NFL": "football/nfl",
    "NCAAF": "football/college-football",
    "NCAAM": "basketball/mens-college-basketball",
    "NCAAW": "basketball/womens-college-basketball",
}


# ----------------------------------------------------------------- transport
def fetch_json(url: str, headers: Optional[Dict[str, str]] = None,
               timeout: float = 20.0,
               transport: Optional[Callable[..., Any]] = None) -> Tuple[Optional[Any], str]:
    """GET a JSON document. Returns (data, error). Never raises for network."""
    if transport is None:
        import requests
        transport = requests.get
    try:
        r = transport(url, headers=headers or {}, timeout=timeout)
        if getattr(r, "status_code", 0) != 200:
            return None, f"HTTP {getattr(r, 'status_code', '?')} for {url}"
        return (r.json() if callable(getattr(r, "json", None)) else r), ""
    except Exception as e:  # noqa: BLE001
        audit.log_failure("sportsdata", f"fetch failed {url}: {e}")
        return None, str(e)[:300]


# ---------------------------------------------------------------- collectors
def espn_scoreboard(league: str, date_yyyymmdd: str,
                    transport: Optional[Callable] = None) -> Tuple[List[GameResult], SourceRecord]:
    src = SourceRecord("espn-scoreboard", OFFICIAL_SOURCES["espn-scoreboard"]["url"],
                       int(time.time()), "secondary-provider", "failed")
    sp = LEAGUE_SPORT_PATHS[league]
    data, err = fetch_json(f"https://site.api.espn.com/apis/site/v2/sports/{sp}/scoreboard?dates={date_yyyymmdd}",
                           headers={"Accept": "application/json"}, transport=transport)
    games: List[GameResult] = []
    if data is None:
        src.detail = err
        return games, src
    for ev in data.get("events", []):
        comp = (ev.get("competitions") or [{}])[0]
        home = away = ""
        hs = as_ = 0
        for c in comp.get("competitors", []):
            score = int((c.get("score") or 0) or 0)
            if c.get("homeAway") == "home":
                home, hs = c.get("team", {}).get("abbreviation", ""), score
            else:
                away, as_ = c.get("team", {}).get("abbreviation", ""), score
        if home and away:
            games.append(GameResult(date=ev.get("date", "")[:10], league=league, home=home,
                                    away=away, home_score=hs, away_score=as_, verified=False,
                                    source=None))
    src.status = "ok" if games else "empty"
    return games, src


def nba_team_stats(transport: Optional[Callable] = None) -> Tuple[Dict[str, Dict[str, float]], SourceRecord]:
    src = SourceRecord("nba-stats", OFFICIAL_SOURCES["nba-stats"]["url"], int(time.time()),
                       "official-league", "failed")
    url = ("https://stats.nba.com/stats/leaguedashteamstats?LeagueID=00&PerMode=Per100Possessions"
           "&MeasureType=Base&Season=2026-27&SeasonType=Regular%20Season")
    data, err = fetch_json(url, headers={
        "User-Agent": "Mozilla/5.0 (compatible; sh-c3c1f71f-research/1.0)",
        "Referer": "https://www.nba.com/", "Accept": "application/json"}, transport=transport)
    out: Dict[str, Dict[str, float]] = {}
    if data is None:
        src.detail = err
        return out, src
    try:
        rs = data["resultSets"][0]
        hdr = rs["headers"]
        i_team = hdr.index("TEAM_ABBREVIATION")
        i_off = hdr.index("OFF_RATING"); i_def = hdr.index("DEF_RATING"); i_pace = hdr.index("PACE")
        for row in rs["rowSet"]:
            out[row[i_team]] = {"off_rating": float(row[i_off]),
                                "def_rating": float(row[i_def]), "pace": float(row[i_pace])}
        src.status = "ok"
    except (KeyError, IndexError, TypeError, ValueError) as e:
        src.detail = f"parse error: {e}"
    return out, src


def nws_point_forecast(lat: float, lon: float,
                       transport: Optional[Callable] = None) -> Tuple[Optional[Dict[str, Any]], SourceRecord]:
    src = SourceRecord("nws-point-forecast", OFFICIAL_SOURCES["nws-point-forecast"]["url"],
                       int(time.time()), "official-weather", "failed")
    data, err = fetch_json(f"https://api.weather.gov/points/{lat},{lon}", headers={
        "User-Agent": "sh-c3c1f71f-research-agent (Arena session; contact: repo owner)",
        "Accept": "application/geo+json"}, transport=transport)
    if data is None:
        src.detail = err
        return None, src
    forecast_url = data.get("properties", {}).get("forecast")
    if not forecast_url:
        src.detail = "no forecast property"
        return None, src
    fc, err2 = fetch_json(forecast_url, headers={"User-Agent": "sh-c3c1f71f-research-agent"},
                          transport=transport)
    if fc is None:
        src.detail = err2
        return None, src
    src.status = "ok"
    return fc, src


def espn_injuries(league: str, transport: Optional[Callable] = None) -> Tuple[InjuryReport, SourceRecord]:
    src = SourceRecord("espn-injuries", OFFICIAL_SOURCES["espn-injuries"]["url"], int(time.time()),
                       "secondary-provider", "failed")
    sp = LEAGUE_SPORT_PATHS[league]
    data, err = fetch_json(f"https://site.api.espn.com/apis/site/v2/sports/{sp}/injuries",
                           headers={"Accept": "application/json"}, transport=transport)
    entries: List[InjuryStatus] = []
    if data is None:
        src.detail = err
        return InjuryReport(int(time.time()), src, entries), src
    now = int(time.time())
    for team in data.get("items", []):
        abbr = (team.get("team") or {}).get("abbreviation", "?")
        for inj in team.get("injuries", []):
            ath = inj.get("athlete") or {}
            entries.append(InjuryStatus(player=ath.get("displayName", ath.get("shortName", "?")),
                                        team=abbr, status=inj.get("status", "unknown"),
                                        detail=inj.get("longComment") or inj.get("shortComment") or "",
                                        report_ts_s=now))
    src.status = "ok" if entries else "empty"
    return InjuryReport(now, src, entries), src


def download_injury_pdf(url: str, out_dir: str,
                        transport: Optional[Callable] = None) -> Tuple[Optional[str], SourceRecord]:
    """Store one injury PDF with its retrieval timestamp (official reports)."""
    src = SourceRecord("injury-pdf", url, int(time.time()), "official-league", "failed")
    os.makedirs(out_dir, exist_ok=True)
    name = uids.unique_name("injury-report", ".pdf", kind="injury-pdf")
    path = os.path.join(out_dir, name)
    if transport is None:
        import requests
        try:
            r = requests.get(url, timeout=30, headers={"User-Agent": "sh-c3c1f71f-research/1.0"})
            if r.status_code == 200:
                with open(path, "wb") as f:
                    f.write(r.content)
                src.status = "ok"
                return path, src
            src.detail = f"HTTP {r.status_code}"
        except Exception as e:  # noqa: BLE001
            src.detail = str(e)[:300]
    else:
        r = transport(url)
        content = getattr(r, "content", None)
        if content:
            with open(path, "wb") as f:
                f.write(content)
            src.status = "ok"
            return path, src
        src.detail = "transport returned no content"
    return None, src


# ------------------------------------------------------------------ fixtures
def _fx_path(name: str) -> str:
    os.makedirs(FIXTURES_DIR, exist_ok=True)
    return os.path.join(FIXTURES_DIR, uids.unique_name(name, ".json", kind="fixture"))


TEAMS: Dict[str, List[Dict[str, Any]]] = {
    "NBA": [
        {"team": "OKC", "off": 119.0, "def": 106.5, "pace": 99.5, "arena": "OKC"},
        {"team": "BOS", "off": 117.5, "def": 108.0, "pace": 97.0, "arena": "BOS"},
        {"team": "DEN", "off": 118.0, "def": 111.0, "pace": 96.5, "arena": "DEN"},
        {"team": "LAL", "off": 114.0, "def": 112.5, "pace": 98.0, "arena": "LAX"},
        {"team": "NYK", "off": 115.5, "def": 110.0, "pace": 95.0, "arena": "NYC"},
        {"team": "MIL", "off": 114.5, "def": 112.0, "pace": 99.0, "arena": "CHI"},
        {"team": "PHX", "off": 113.0, "def": 114.0, "pace": 98.5, "arena": "LAX"},
        {"team": "PHI", "off": 112.0, "def": 111.5, "pace": 96.0, "arena": "NYC"},
    ],
    "NFL": [
        {"team": "KC", "off": 28.5, "def": 18.0, "pace": 63.0, "arena": "KC"},
        {"team": "BUF", "off": 27.0, "def": 19.5, "pace": 62.0, "arena": "BUF"},
        {"team": "SF", "off": 25.5, "def": 20.0, "pace": 64.0, "arena": "SFO"},
        {"team": "DAL", "off": 24.0, "def": 22.0, "pace": 63.5, "arena": "DAL"},
    ],
    "NCAAF": [
        {"team": "ALA", "off": 38.0, "def": 15.0, "pace": 74.0, "arena": "BHM"},
        {"team": "GEO", "off": 33.0, "def": 17.0, "pace": 73.0, "arena": "ATL"},
        {"team": "MICH", "off": 30.0, "def": 20.0, "pace": 72.0, "arena": "DTW"},
        {"team": "OSU", "off": 35.0, "def": 16.0, "pace": 75.0, "arena": "CMH"},
    ],
    "NCAAM": [
        {"team": "DUKE", "off": 82.0, "def": 66.0, "pace": 68.0, "arena": "RDU"},
        {"team": "KAN", "off": 80.0, "def": 68.0, "pace": 70.0, "arena": "MCI"},
        {"team": "UCON", "off": 78.0, "def": 67.0, "pace": 66.0, "arena": "BDL"},
        {"team": "HOU", "off": 77.0, "def": 62.0, "pace": 65.0, "arena": "IAH"},
    ],
    "NCAAW": [
        {"team": "SC", "off": 76.0, "def": 55.0, "pace": 66.0, "arena": "CAE"},
        {"team": "UCONW", "off": 74.0, "def": 57.0, "pace": 67.0, "arena": "BDL"},
        {"team": "IOWA", "off": 72.0, "def": 62.0, "pace": 68.0, "arena": "DSM"},
        {"team": "LSU", "off": 71.0, "def": 60.0, "pace": 65.0, "arena": "BTR"},
    ],
}

PROP_PLAYERS: List[Dict[str, Any]] = [
    # (player, team, league, stat, true_mean, sd, line)
    # SGA and Tatum are designed to clear ~9+/10 (low lines) -> parlay legs;
    # the post-processing below pins their last-10 clearance deterministically.
    {"player": "A. SGA", "team": "OKC", "league": "NBA", "stat": "points", "mean": 31.5, "sd": 5.0, "line": 25.5},
    {"player": "J. Tatum", "team": "BOS", "league": "NBA", "stat": "points", "mean": 30.0, "sd": 6.0, "line": 24.5},
    {"player": "N. Jokic", "team": "DEN", "league": "NBA", "stat": "rebounds", "mean": 12.4, "sd": 3.4, "line": 12.5},
    {"player": "T. Maxey", "team": "PHI", "league": "NBA", "stat": "assists", "mean": 6.1, "sd": 2.2, "line": 6.5},
    {"player": "J. Brunson", "team": "NYK", "league": "NBA", "stat": "points", "mean": 26.0, "sd": 6.5, "line": 25.5},
    {"player": "D. Mitchell", "team": "MIL", "league": "NBA", "stat": "points", "mean": 24.0, "sd": 7.0, "line": 25.5},
]

WEATHER_CITIES: List[Dict[str, Any]] = [
    {"city": "NYC", "lat": 40.7128, "lon": -74.0060, "true_high_f": 44, "sd": 3.0, "threshold_f": 45},
    {"city": "CHI", "lat": 41.8781, "lon": -87.6298, "true_high_f": 38, "sd": 4.0, "threshold_f": 40},
    {"city": "MIA", "lat": 25.7617, "lon": -80.1918, "true_high_f": 78, "sd": 2.5, "threshold_f": 76},
    {"city": "LAX", "lat": 34.0522, "lon": -118.2437, "true_high_f": 68, "sd": 3.5, "threshold_f": 66},
    {"city": "HOU", "lat": 29.7604, "lon": -95.3698, "true_high_f": 71, "sd": 3.2, "threshold_f": 72},
]


def seed_fixtures(now_s: Optional[int] = None, days: int = 30,
                  rng_seed: int = 777) -> Dict[str, str]:
    """Generate the deterministic synthetic universe into data/fixtures.

    Everything is labeled status=fixture. Teams have true latent strengths;
    results, markets, forecasts, and observations are sampled from them so
    estimators have genuine signal and genuine noise to measure.
    """
    rng = random.Random(rng_seed)
    now = int(now_s if now_s is not None else time.time())
    import datetime
    today = datetime.datetime.fromtimestamp(now, datetime.timezone.utc).date()

    # --- teams & stats ---
    teams = {lg: [dict(t) for t in ts] for lg, ts in TEAMS.items()}
    for lg in teams:
        for t in teams[lg]:
            t["league"] = lg
    for lg, ts in teams.items():
        for t in ts:
            t.setdefault("elo", 1500.0)

    # --- results history with market close prices for backtests ---
    results = []
    for d in range(days, 0, -1):
        day = today - datetime.timedelta(days=d)
        for lg, ts in teams.items():
            if lg in ("NBA",):
                n_games = 2
            else:
                n_games = 1
            for _ in range(n_games):
                h, a = rng.sample(ts, 2)
                if lg in ("NBA", "NCAAM", "NCAAW"):
                    margin_mean = ((h["off"] - a["def"]) - (a["off"] - h["def"])) / 2 + 2.5
                    sd = 11.5
                else:
                    margin_mean = (h["off"] - a["def"]) - (a["off"] - h["def"]) + 1.8
                    sd = 13.5
                margin = rng.gauss(margin_mean, sd)
                hs = int(round((h["off"] + a["off"]) / 2 + margin / 2))
                as_ = int(round((h["off"] + a["off"]) / 2 - margin / 2))
                if abs(hs - as_) < 1:
                    hs += 1
                p_home = _norm_cdf(max(-20, min(20, margin_mean)) / sd)
                close_c = int(round(100 * min(0.97, max(0.03, p_home + rng.gauss(0, 0.03)))))
                quarters = []
                for _q in range(4 if lg not in ("NFL", "NCAAF") else 4):
                    qh = max(0, int(round(hs / 4 + rng.gauss(0, 3))))
                    qa = max(0, int(round(as_ / 4 + rng.gauss(0, 3))))
                    quarters.append([qh, qa])
                results.append({
                    "date": day.isoformat(), "league": lg, "home": h["team"], "away": a["team"],
                    "home_score": hs, "away_score": as_, "quarter_scores": quarters,
                    "market_close_c": close_c, "verified": True,
                    "source": "fixture://results-history"})

    # --- props history (last 20 games per player) ---
    props = []
    for pl in PROP_PLAYERS:
        for g in range(20, 0, -1):
            day = today - datetime.timedelta(days=g)
            v = rng.gauss(pl["mean"], pl["sd"])
            v = round(v, 1)
            props.append({
                "player": pl["player"], "team": pl["team"], "league": pl["league"],
                "date": day.isoformat(), "stat": pl["stat"], "value": v,
                "minutes": round(rng.uniform(28, 36), 1),
                "career_avg": round(pl["mean"] + rng.gauss(0, 0.4), 1),
                "season_avg": round(pl["mean"] + rng.gauss(0, 0.8), 1),
                "career_sd": round(pl["sd"], 2)})
    # deterministic 9-of-10 clearers for the parlay builder (fixture design):
    # force SGA's and Tatum's most recent 10 games above their lines (9 hits,
    # 1 miss — Tatum's day-2 miss keeps the base-rate lesson visible).
    for pl, force_miss_day in ((PROP_PLAYERS[0], None), (PROP_PLAYERS[1], 2)):
        rows = [p for p in props if p["player"] == pl["player"]]
        rows_sorted = sorted(rows, key=lambda r: r["date"])[-10:]
        for r in rows_sorted:
            r["value"] = round(pl["line"] + rng.uniform(1.0, 6.0), 1)
        if force_miss_day:
            rows_sorted[-force_miss_day]["value"] = round(pl["line"] - rng.uniform(0.5, 3.0), 1)

    # --- injury reports (3 consecutive; one status change) ---
    base_ts = now - 36 * 3600
    inj = []
    for rep_i, delta_h in enumerate((36, 24, 6)):
        entries = [
            {"player": "J. Tatum", "team": "BOS", "status": "probable",
             "detail": "right ankle; upgraded"},
            {"player": "T. Maxey", "team": "PHI", "status": "out" if rep_i == 2 else "questionable",
             "detail": "hamstring — status change triggers minutes/usage adjustment"},
            {"player": "D. Mitchell", "team": "MIL", "status": "probable",
             "detail": "returning from 2-game absence"},
        ]
        inj.append({"report_ts_s": base_ts + delta_h * 3600,
                    "source": "fixture://injury-report",
                    "entries": entries})

    # --- weather forecast revisions + observations ---
    wx = []
    for c in WEATHER_CITIES:
        revisions = []
        for lag_h, bias in ((48, -3.0), (24, -1.5), (12, -0.4)):
            revisions.append({"lag_h": lag_h,
                              "forecast_high_f": round(c["true_high_f"] + bias + rng.gauss(0, 1.0), 1),
                              "t_s": now - lag_h * 3600})
        wx.append({**c, "revisions": revisions,
                   "observed_high_f": round(c["true_high_f"] + rng.gauss(0, 1.0), 1),
                   "observed_at_s": now})

    # --- upcoming slate (games over the next ~8 hours of mock time) ---
    slate = []
    games_slate = [
        ("NBA", "OKC", "PHX"), ("NBA", "BOS", "MIL"), ("NBA", "DEN", "PHI"),
        ("NBA", "NYK", "LAL"),
        ("NFL", "KC", "BUF"), ("NCAAF", "ALA", "GEO"), ("NCAAM", "DUKE", "KAN"),
        ("NCAAM", "HOU", "UCON"), ("NCAAW", "SC", "IOWA"),
    ]
    for i, (lg, h, a) in enumerate(games_slate):
        start = now + 3600 + i * 2700
        slate.append({"league": lg, "home": h, "away": a, "start_s": start,
                      "event_ticker": f"KXDEVENT-{lg}-{h}{a}",
                      "home_ticker": f"KXD{lg}-{h}-{a}-WIN",
                      "away_ticker": f"KXD{lg}-{a}-{h}-WIN"})

    out = {}
    for name, payload in (
            ("teams", {"teams": teams}),
            ("results-history", {"games": results}),
            ("props-history", {"games": props}),
            ("injury-reports", {"reports": inj}),
            ("weather-forecasts", {"cities": wx}),
            ("upcoming-slate", {"games": slate, "now_s": now}),
    ):
        p = _fx_path(name)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(payload, f, sort_keys=True, indent=1)
        out[name] = p
    audit.record("fixtures", "seeded", files=out, rng_seed=rng_seed, now_s=now)
    return out


def load_fixture(name: str) -> Optional[Dict[str, Any]]:
    for p in sorted(os.listdir(FIXTURES_DIR)) if os.path.isdir(FIXTURES_DIR) else []:
        if p.startswith(name + "__") and p.endswith(".json"):
            with open(os.path.join(FIXTURES_DIR, p), "r", encoding="utf-8") as f:
                return json.load(f)
    return None


def fixture_source(kind: str) -> SourceRecord:
    return SourceRecord(f"fixture-{kind}", "fixture://" + kind, int(time.time()),
                        "synthetic", "fixture", "deterministic sandbox fixture")


# --------------------------------------------------------- freshness gates
def check_freshness(records: List[SourceRecord], max_age_s: int,
                    now_s: Optional[int] = None) -> Tuple[bool, List[Dict[str, Any]]]:
    """Freshness gate: every live record (status=ok) must be recent enough."""
    now = now_s or int(time.time())
    detail = []
    ok = True
    for r in records:
        if r.status != "ok":
            continue
        age = r.age_s(now)
        rec_ok = age <= max_age_s
        ok = ok and rec_ok
        detail.append({"source": r.source_id, "age_s": age, "max_age_s": max_age_s,
                       "fresh": rec_ok})
    return ok, detail


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + _erf(x / 1.4142135623730951))


def _erf(x: float) -> float:
    # Abramowitz-Stegun 7.1.26
    s = 1 if x >= 0 else -1
    x = abs(x)
    t = 1.0 / (1.0 + 0.3275911 * x)
    y = 1.0 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * pow(2.718281828459045, -x * x)
    return s * y
