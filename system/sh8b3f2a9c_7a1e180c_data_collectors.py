"""Data collectors with provenance (logical: data_collectors.py).

Every fetch records {source_url, retrieved_at, ok, error}. Failures are
logged to the limitations log and collection CONTINUES with other sources
(never halts the pipeline). Sources:
- Kalshi demo public REST (markets/events/series/candlesticks) via client.
- ESPN public scoreboard/schedule/standings JSON (unofficial but public;
  used for schedule+finals, cross-checked field: quarter linescores).
  NOTE flagged for review: ESPN is not the league's official feed. The
  settlement code only settles on status=final with complete linescores,
  and the report names the source URL per game.
- NBA official injury report PDFs: https://official.nba.com/nba-injury-report/
  (fetch page, extract PDF links, store PDF bytes + timestamp, diff text).
- NWS weather: https://api.weather.gov/points/{lat},{lon} then forecast URL.
- NBA stats pages (traditional/opponent/advanced): stats.nba.com endpoints
  require browser-like headers and often 403 from datacenter IPs; adapter
  attempts and logs honestly (see LIMITATIONS).
"""
from __future__ import annotations
import hashlib, json, re, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path
try:
    from . import sh8b3f2a9c_0b133c93_config as cfg
except ImportError:
    import sh8b3f2a9c_0b133c93_config as cfg

UA = {"User-Agent": "SaveHumanityResearch/1.0 (+github-actions; demo research only)",
      "Accept": "application/json, text/html, application/pdf"}

def now_iso(): return datetime.now(timezone.utc).isoformat()
def ts_epoch(): return int(time.time())

def http_get(url: str, timeout=15, binary=False, headers=None):
    merged = dict(UA); merged.update(headers or {})
    req = urllib.request.Request(url, headers=merged)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
        return data if binary else data.decode("utf-8", errors="replace")

def fetch_json(url: str, source_label: str, headers=None) -> dict:
    rec = {"source_url": url, "source_label": source_label, "retrieved_at": now_iso(), "ok": False}
    try:
        rec["data"] = json.loads(http_get(url, headers=headers))
        rec["ok"] = True
    except Exception as e:
        rec["error"] = f"{type(e).__name__}: {e}"
    return rec

def fetch_text(url: str, source_label: str) -> dict:
    rec = {"source_url": url, "source_label": source_label, "retrieved_at": now_iso(), "ok": False}
    try:
        rec["data"] = http_get(url); rec["ok"] = True
    except Exception as e:
        rec["error"] = f"{type(e).__name__}: {e}"
    return rec

# ---------------- ESPN sports ------------------------------------------
def espn_scoreboard(league: str, date_yyyymmdd: str | None = None) -> dict:
    path = cfg.LEAGUES_ESPN.get(league)
    if not path: return {"ok": False, "error": f"unknown league {league}"}
    url = f"{cfg.ESPN_BASE}/{path}/scoreboard" + (f"?dates={date_yyyymmdd}" if date_yyyymmdd else "")
    raw = fetch_json(url, f"ESPN {league} scoreboard")
    if not raw.get("ok"): return raw
    games = []
    for ev in raw["data"].get("events", []):
        comp = (ev.get("competitions") or [{}])[0]
        teams = {}
        lines = {}
        for c in comp.get("competitors", []):
            ab = c.get("team", {}).get("abbreviation")
            teams[c.get("homeAway")] = ab
            try: scores = [float(x.get("value")) for x in c.get("linescores", [])]
            except Exception: scores = []
            lines[ab] = scores
            if c.get("score") not in (None, ""):
                pass
        def _score(ha):
            for c in comp.get("competitors", []):
                if c.get("homeAway") == ha:
                    try: return float(c.get("score"))
                    except Exception: return None
            return None
        st = (comp.get("status", {}) or {}).get("type", {})
        games.append({
            "game_id": f"espn-{ev.get('id')}", "league": league,
            "date": (ev.get("date") or "")[:10], "start_utc": ev.get("date"),
            "home": teams.get("home"), "away": teams.get("away"),
            "home_score": _score("home"), "away_score": _score("away"),
            "home_linescores": lines.get(teams.get("home")), "away_linescores": lines.get(teams.get("away")),
            "status": st.get("name") or st.get("state"), "completed": bool(st.get("completed")),
            "venue": (comp.get("venue") or {}).get("fullName"),
            "source_url": url, "retrieved_at": raw["retrieved_at"],
        })
    return {"ok": True, "source_url": url, "retrieved_at": raw["retrieved_at"], "games": games}

def espn_standings(league: str) -> dict:
    path = cfg.LEAGUES_ESPN.get(league)
    if not path: return {"ok": False, "error": "unknown league"}
    url = f"{cfg.ESPN_BASE}/{path}/standings"
    return fetch_json(url, f"ESPN {league} standings")

def nba_stats_page(kind: str = "traditional") -> dict:
    """Attempt stats.nba.com league leaders (traditional/opponent ignored by
    this endpoint; full three-page re-cut is logged as a limitation when 403).
    kind in {traditional, opponent, advanced} is recorded for provenance."""
    url = ("https://stats.nba.com/stats/leagueLeaders?LeagueID=00&PerMode=Totals"
           f"&Season=2026-27&SeasonType=Regular%20Season&StatCategory=PTS")
    rec = fetch_text(url, f"NBA stats {kind} (attempt)")
    rec["kind_attempted"] = kind
    if not rec.get("ok"):
        rec["note"] = "stats.nba.com commonly blocks datacenter IPs (403). Adapter logs failure; ESPN/fixture fallback used. Re-cut of traditional/opponent/advanced pages pending manual review."
    return rec

# ---------------- injuries ---------------------------------------------
def fetch_nba_injury_pdfs(store_dir: Path) -> dict:
    """Store every injury PDF with timestamp; diff consecutive reports by player-status lines."""
    store_dir = Path(store_dir); store_dir.mkdir(parents=True, exist_ok=True)
    index_url = "https://official.nba.com/nba-injury-report/"
    page = fetch_text(index_url, "NBA official injury report index")
    result = {"index": {"url": index_url, "retrieved_at": page.get("retrieved_at"), "ok": page.get("ok")},
              "pdfs": [], "diff_vs_previous": None}
    if not page.get("ok"):
        result["error"] = page.get("error"); return result
    links = sorted(set(re.findall(r'href="([^"]+\.pdf[^"]*)"', page["data"], flags=re.I)))
    for link in links[:5]:
        url = urllib.parse.urljoin(index_url, link)
        try:
            blob = http_get(url, binary=True)
            h = hashlib.sha256(blob).hexdigest()[:16]
            name = f"{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}_{h}.pdf"
            (store_dir / name).write_bytes(blob)
            textish = blob.decode("latin-1", errors="ignore")
            players = sorted(set(re.findall(r"([A-Z][a-z]+,?\s[A-Z][a-z]+(?:\s[A-Z][a-z]+)?)\s*[-—:]\s*(Out|Questionable|Doubtful|Probable)", textish)))
            result["pdfs"].append({"url": url, "stored": name, "sha256_16": h, "bytes": len(blob),
                                   "retrieved_at": now_iso(), "status_lines_seen": players[:50]})
        except Exception as e:
            result["pdfs"].append({"url": url, "error": f"{type(e).__name__}: {e}"})
    prev_files = sorted(store_dir.glob("*.pdf"))
    if len(prev_files) >= 2:
        def statuses(p: Path):
            t = p.read_bytes().decode("latin-1", errors="ignore")
            return set(re.findall(r"([A-Z][a-z]+,?\s[A-Z][a-z]+(?:\s[A-Z][a-z]+)?)\s*[-—:]\s*(Out|Questionable|Doubtful|Probable)", t))
        cur, prev = statuses(prev_files[-1]), statuses(prev_files[-2])
        result["diff_vs_previous"] = {
            "from": prev_files[-2].name, "to": prev_files[-1].name,
            "added": sorted(cur - prev), "removed_or_changed": sorted(prev - cur),
            "note": "Regex diff over raw PDF text — compressed streams may under-report; flagged for review."}
    return result

# ---------------- weather (NWS) -----------------------------------------
def nws_forecast(lat: float, lon: float) -> dict:
    pts = fetch_json(f"https://api.weather.gov/points/{lat},{lon}", "NWS points")
    if not pts.get("ok"): return pts
    furl = (((pts["data"].get("properties") or {}).get("forecast")) or "")
    if not furl: return {"ok": False, "error": "no forecast url in NWS points response"}
    fc = fetch_json(furl, "NWS forecast")
    periods = (((fc.get("data") or {}).get("properties") or {}).get("periods") or []) if fc.get("ok") else []
    return {"ok": fc.get("ok"), "retrieved_at": fc.get("retrieved_at"), "source_url": furl,
            "periods_seen": periods[:4], "error": fc.get("error")}

# ---------------- Kalshi time-price -------------------------------------
def kalshi_time_price_series(client, series_ticker: str, ticker: str, hours_back: int = 24) -> dict:
    end = ts_epoch(); start = end - hours_back * 3600
    try:
        data = client.get_candlesticks(series_ticker, ticker, start, end, period_interval=60)
        candles = data.get("candlesticks") or []
        rows = []
        for c in candles:
            yes = c.get("price") or {}
            rows.append({"ts": c.get("end_period_ts"), "ticker": ticker,
                         "yes_mid": ((yes.get("mean") or {}).get("close_dollars") if isinstance(yes.get("mean"), dict) else None),
                         "raw": c})
        return {"ok": True, "rows": rows, "source": "kalshi_demo_candlesticks_1m"}
    except Exception as e:
        return {"ok": False, "error": f"{type(e).__name__}: {e}", "rows": []}

def detect_sharp_moves(rows: list[dict], window_seconds: int = 3600, threshold: float = cfg.SHARP_MOVE_USD) -> list[dict]:
    """Flag moves >= $0.10 within window. Rows need ts + yes_mid/price."""
    pts = []
    for r in rows:
        p = r.get("yes_mid") or r.get("price")
        if r.get("ts") is not None and p is not None:
            try: pts.append((int(r["ts"]), float(p)))
            except Exception: pass
    pts.sort(); moves = []
    for i in range(len(pts)):
        for j in range(i+1, len(pts)):
            if pts[j][0] - pts[i][0] > window_seconds: break
            d = pts[j][1] - pts[i][1]
            if abs(d) >= threshold:
                moves.append({"from_ts": pts[i][0], "to_ts": pts[j][0], "from_price": pts[i][1],
                              "to_price": pts[j][1], "change": round(d, 4), "window_seconds": window_seconds})
                break
    return moves

def news_search_url(query: str) -> str:
    return "https://news.google.com/search?q=" + urllib.parse.quote(query)

def load_bundled_snapshot(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))

# ---------------- Phase-2 additions --------------------------------------
def _yes_price(market: dict):
    for k in ("yes_ask_dollars", "last_price_dollars", "yes_bid_dollars", "previous_price_dollars"):
        v = market.get(k)
        if v not in (None, "", "0.0000"):
            try: return float(v)
            except ValueError: pass
    return None

def poll_market_prices(client, series_tickers=None, status="open", limit=100) -> dict:
    """Poll Kalshi demo public markets across candidate series; each row is
    one (price USD, epoch seconds) observation for time-price tracking."""
    series = series_tickers or sorted({s for v in cfg.KALSHI_SERIES_CANDIDATES.values() for s in v})
    rows, markets, log = [], [], []
    epoch = ts_epoch(); retrieved = now_iso()
    for st in series:
        try:
            data = client.list_markets(series_ticker=st, status=status, limit=limit)
            ms = data.get("markets", []) or []
            markets.extend(ms)
            for m in ms:
                rows.append({"ts": epoch, "retrieved_at": retrieved, "ticker": m.get("ticker"),
                             "title": m.get("title"), "status": m.get("status"), "result": m.get("result"),
                             "price_usd": _yes_price(m), "yes_bid_dollars": m.get("yes_bid_dollars"),
                             "yes_ask_dollars": m.get("yes_ask_dollars"),
                             "volume_24h_fp": m.get("volume_24h_fp"), "source": "kalshi_demo_poll"})
            log.append({"label": f"Kalshi poll {st}", "ok": True, "retrieved_at": retrieved,
                        "source_url": f"{cfg.KALSHI_READ_BASE}/markets?series_ticker={st}&status={status}", "error": ""})
        except Exception as e:
            log.append({"label": f"Kalshi poll {st}", "ok": False, "retrieved_at": retrieved,
                        "source_url": f"{cfg.KALSHI_READ_BASE}/markets?series_ticker={st}", "error": f"{type(e).__name__}: {e}"})
    return {"rows": rows, "markets": markets, "log": log}

RESOLVED_STATUSES = {"determined", "finalized", "settled"}

def _is_resolved(m: dict) -> bool:
    return m.get("result") in ("yes", "no")

def update_tracker_state(state: dict, markets: list[dict], retrieved_at: str):
    """Track tickers until resolved. Returns (new_state, resolutions) where a
    resolution row is emitted exactly once per ticker (result yes/no)."""
    state = dict(state or {}); resolutions = []
    for m in markets:
        t = m.get("ticker")
        if not t:
            continue
        prev = state.get(t, {})
        cur = {"last_seen": retrieved_at, "status": m.get("status"), "result": m.get("result") or "",
               "price_usd": _yes_price(m), "title": m.get("title", "")}
        if prev.get("resolved"):
            state[t] = {**prev, "last_seen": retrieved_at, "status": m.get("status"), "price_usd": cur["price_usd"]}
            continue
        if _is_resolved(m):
            resolutions.append({"ticker": t, "title": m.get("title", ""), "result": m.get("result"),
                                "resolved_yes_no": m.get("result"), "status": m.get("status"),
                                "detected_at": retrieved_at, "price_usd": cur["price_usd"],
                                "source": "kalshi_demo_poll"})
            state[t] = {**cur, "first_seen": prev.get("first_seen", retrieved_at),
                        "resolved": True, "resolved_at": retrieved_at}
        else:
            state[t] = {**prev, **cur, "first_seen": prev.get("first_seen", retrieved_at), "resolved": False}
    return state, resolutions

def load_json_file(path: Path, default):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return default

def save_json_file(path: Path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, indent=2, sort_keys=True), encoding="utf-8")

def _result_key(r: dict):
    return r.get("game_id") or f"{r.get('league')}|{r.get('date')}|{r.get('away')}@{r.get('home')}"

def append_results_history(path: Path, rows: list[dict]) -> int:
    """Append verified completed results, deduped by game_id/date/teams."""
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    seen = set()
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try: seen.add(_result_key(json.loads(line)))
                except Exception: pass
    added = 0
    with path.open("a", encoding="utf-8") as f:
        for r in rows:
            if r.get("home_score") is None or r.get("away_score") is None:
                continue
            k = _result_key(r)
            if k in seen:
                continue
            seen.add(k); added += 1
            f.write(json.dumps(r, sort_keys=True) + "\n")
    return added

def load_results_history(path: Path) -> list[dict]:
    p = Path(path)
    if not p.exists():
        return []
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try: out.append(json.loads(line))
            except Exception: pass
    return out

def backfill_results(leagues, days_back: int, path: Path, fetcher=None, today=None) -> dict:
    """Fetch dated ESPN scoreboards for the last `days_back` days and append
    completed finals to the history file (model input accumulation)."""
    from datetime import date as _date, timedelta as _td
    fetcher = fetcher or espn_scoreboard
    today = today or _date.today()
    collected, attempts, ok_attempts, log = [], 0, 0, []
    for league in leagues:
        for offset in range(days_back, 0, -1):
            d = today - _td(days=offset)
            attempts += 1
            try:
                r = fetcher(league, d.strftime("%Y%m%d"))
            except Exception as e:
                log.append({"label": f"backfill {league} {d}", "ok": False, "error": f"{type(e).__name__}: {e}"})
                continue
            if r.get("ok"):
                ok_attempts += 1
                for g in r.get("games", []):
                    if g.get("completed") and g.get("home_score") is not None and g.get("away_score") is not None:
                        collected.append(g)
            else:
                log.append({"label": f"backfill {league} {d}", "ok": False, "error": r.get("error", "")})
    added = append_results_history(path, collected)
    return {"ok": ok_attempts > 0, "attempts": attempts, "ok_attempts": ok_attempts,
            "collected_finals": len(collected), "added_to_history": added,
            "history_total": len(load_results_history(path)), "log": log}

def parse_result_sets(payload) -> list[dict]:
    """Generic stats.nba.com payload -> [{name, headers, rows:[dict]}]."""
    if not isinstance(payload, dict):
        return []
    out = []
    for rs in payload.get("resultSets") or []:
        headers = rs.get("headers") or []
        rows = [{h: (row[i] if i < len(row) else None) for i, h in enumerate(headers)}
                for row in (rs.get("rowSet") or [])]
        out.append({"name": rs.get("name"), "headers": headers, "rows": rows})
    return out

def _num(row, *keys):
    for k in keys:
        if row and row.get(k) is not None:
            try: return float(row[k])
            except Exception: pass
    return None

def _team_key(row):
    for k in ("TEAM_ABBREVIATION", "TEAM_ABBR"):
        if row.get(k):
            return str(row[k]).upper()
    if row.get("TEAM_SLUG"):
        return str(row["TEAM_SLUG"]).upper()
    if row.get("TEAM"):
        return str(row["TEAM"]).upper()
    return None

def recut_team_inputs(traditional_rows, opponent_rows, advanced_rows) -> list[dict]:
    """Re-cut the three official pages into model inputs per team:
    pf/pa per game (traditional + opponent), pace/ratings (advanced),
    blended diff_recut = mean(base_diff, rating-implied diff) when both
    exist. Tolerant of column naming; missing pieces stay None (logged
    downstream), never invented."""
    def idx(rows):
        d = {}
        for r in rows or []:
            k = _team_key(r)
            if k: d[k] = r
        return d
    trad, opp, adv = idx(traditional_rows), idx(opponent_rows), idx(advanced_rows)
    out = []
    for team in sorted(set(trad) | set(opp) | set(adv)):
        t, o, a = trad.get(team, {}), opp.get(team, {}), adv.get(team, {})
        gp = _num(t, "GP", "GAMES_PLAYED") or _num(o, "GP") or _num(a, "GP")
        pf_total = _num(t, "PTS", "PS")
        pa_total = _num(t, "OPP_PTS", "PTS_AGAINST", "PA") or _num(o, "PTS", "PS")
        pf = pf_total / gp if (pf_total is not None and gp) else pf_total
        pa = pa_total / gp if (pa_total is not None and gp) else pa_total
        base_diff = (pf - pa) if (pf is not None and pa is not None) else None
        pace = _num(a, "PACE")
        off, dfn = _num(a, "OFF_RATING", "OFFRTG"), _num(a, "DEF_RATING", "DEFRTG")
        rating_diff = None
        if off is not None and dfn is not None:
            rating_diff = (off - dfn) * ((pace / 100.0) if pace else 1.0)
        diffs = [x for x in (base_diff, rating_diff) if x is not None]
        out.append({"team": team, "gp": gp, "pf_game": round(pf, 3) if pf is not None else None,
                    "pa_game": round(pa, 3) if pa is not None else None,
                    "base_diff": round(base_diff, 3) if base_diff is not None else None,
                    "pace": pace, "off_rtg": off, "def_rtg": dfn,
                    "rating_diff": round(rating_diff, 3) if rating_diff is not None else None,
                    "diff_recut": round(sum(diffs) / len(diffs), 3) if diffs else None})
    return out

NBA_TEAM_STATS_URL = ("https://stats.nba.com/stats/leagueteamstats?LeagueID=00&Season=2026-27"
                      "&SeasonType=Regular%20Season&PerMode=Totals&MeasureType={measure}")
NBA_BROWSER_HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                                     "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
                       "Referer": "https://www.nba.com/"}

def fetch_nba_team_stats(kind: str, season="2026-27") -> dict:
    """Fetch one official team-stats page (traditional/opponent/advanced).
    stats.nba.com often 403s datacenter IPs — failure is returned honestly
    with provenance; the pipeline continues with results-derived inputs."""
    measure = {"traditional": "Base", "opponent": "Opponent", "advanced": "Advanced"}.get(kind, "Base")
    url = NBA_TEAM_STATS_URL.format(measure=measure).replace("2026-27", season)
    rec = fetch_json(url, f"NBA team stats {kind} (official page attempt)", headers=NBA_BROWSER_HEADERS)
    out = {"ok": False, "kind": kind, "source_url": url, "retrieved_at": rec.get("retrieved_at"),
           "error": rec.get("error", ""), "rows": [], "sets": []}
    if rec.get("ok"):
        sets = parse_result_sets(rec["data"])
        out["sets"] = [s["name"] for s in sets]
        out["rows"] = sets[0]["rows"] if sets else []
        out["ok"] = bool(out["rows"])
        if not out["rows"]:
            out["error"] = "payload parsed but no rows (endpoint/shape changed?)"
    else:
        out["note"] = ("stats.nba.com commonly blocks datacenter IPs (403). Attempt logged; "
                       "traditional/opponent/advanced re-cut falls back to results-derived pf/pa.")
    return out

def parse_geocode_results(data) -> dict | None:
    """Pure parser for Nominatim JSON (first hit)."""
    if not isinstance(data, list) or not data:
        return None
    h = data[0]
    try:
        return {"lat": float(h["lat"]), "lon": float(h["lon"]), "display_name": h.get("display_name"),
                "name": h.get("name"), "osm_type": h.get("osm_type"), "osm_id": h.get("osm_id"),
                "licence": h.get("licence")}
    except Exception:
        return None

def geocode_venue(query: str) -> dict:
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
        {"q": query, "format": "jsonv2", "limit": 1})
    rec = fetch_json(url, "OpenStreetMap Nominatim geocode")
    hit = parse_geocode_results(rec.get("data")) if rec.get("ok") else None
    return {"ok": hit is not None, "query": query, "source_url": url,
            "retrieved_at": rec.get("retrieved_at"), "error": rec.get("error", ""), **(hit or {})}

def analyze_time_price(rows: list[dict]) -> list[dict]:
    """Per-ticker time-price analytics: span seconds, change, realized vol
    (sd of price diffs), lag-1 autocorrelation of diffs, max drawdown,
    sharp-move count (>= $0.10). Rows need ts + price_usd/yes_mid/price."""
    import statistics
    by_ticker: dict[str, list] = {}
    for r in rows or []:
        p = r.get("price_usd") or r.get("yes_mid") or r.get("price")
        if r.get("ticker") and r.get("ts") is not None and p is not None:
            try: by_ticker.setdefault(r["ticker"], []).append((int(r["ts"]), float(p)))
            except Exception: pass
    out = []
    for ticker, pts in sorted(by_ticker.items()):
        pts.sort()
        prices = [p for _, p in pts]
        diffs = [round(prices[i+1] - prices[i], 6) for i in range(len(prices) - 1)]
        autocorr = None
        if len(diffs) >= 4:
            try: autocorr = round(statistics.correlation(diffs[:-1], diffs[1:]), 3)
            except Exception: autocorr = None
        peak, max_dd = prices[0], 0.0
        for p in prices:
            peak = max(peak, p); max_dd = max(max_dd, peak - p)
        sharp = detect_sharp_moves([{"ts": t, "yes_mid": p} for t, p in pts])
        out.append({"ticker": ticker, "n": len(pts), "first_ts": pts[0][0], "last_ts": pts[-1][0],
                    "span_seconds": pts[-1][0] - pts[0][0],
                    "first_price": prices[0], "last_price": prices[-1],
                    "change_usd": round(prices[-1] - prices[0], 4),
                    "realized_vol_diff_sd": round(statistics.pstdev(diffs), 4) if len(diffs) > 1 else 0.0,
                    "lag1_autocorr_diffs": autocorr, "max_drawdown": round(max_dd, 4),
                    "sharp_moves_ge_010": len(sharp)})
    return out

def age_hours(retrieved_iso: str | None) -> float | None:
    if not retrieved_iso: return None
    try:
        t = datetime.fromisoformat(str(retrieved_iso).replace("Z", "+00:00"))
        return (datetime.now(timezone.utc) - t).total_seconds() / 3600.0
    except Exception:
        return None

# ---------------- Phase-3 additions: standings + weather ------------------
def load_jsonl(path: Path) -> list[dict]:
    p = Path(path)
    if not p.exists():
        return []
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try: out.append(json.loads(line))
            except Exception: pass
    return out

def append_jsonl(path: Path, obj: dict):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with Path(path).open("a", encoding="utf-8") as f:
        f.write(json.dumps(obj, sort_keys=True) + "\n")

def parse_espn_standings(payload) -> list[dict]:
    """Tolerant walker over ESPN standings JSON: any {team:{abbreviation},
    stats:[{name: wins/losses/...}]} node becomes a W/L record."""
    records: dict[str, dict] = {}
    def _i(x):
        try: return int(float(x))
        except Exception: return None
    def walk(node):
        if isinstance(node, dict):
            team = node.get("team")
            if isinstance(team, dict) and team.get("abbreviation") and isinstance(node.get("stats"), list):
                sm = {}
                for s in node["stats"]:
                    if isinstance(s, dict) and s.get("name"):
                        sm[str(s["name"]).lower()] = s.get("displayValue", s.get("value"))
                if sm.get("wins") is not None or sm.get("losses") is not None:
                    ab = team["abbreviation"]
                    records[ab] = {"team": ab, "name": team.get("displayName") or team.get("name"),
                                   "wins": _i(sm.get("wins")), "losses": _i(sm.get("losses")),
                                   "win_pct": sm.get("winpercent") or sm.get("winpct")}
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)
    walk(payload)
    return [records[k] for k in sorted(records)]

def fetch_standings_records(league: str) -> dict:
    raw = espn_standings(league)
    if not raw.get("ok"):
        return {"ok": False, "league": league, "records": [], "error": raw.get("error", ""),
                "source_url": raw.get("source_url", ""), "retrieved_at": raw.get("retrieved_at")}
    records = parse_espn_standings(raw.get("data"))
    return {"ok": bool(records), "league": league, "records": records,
            "source_url": raw.get("source_url", ""), "retrieved_at": raw.get("retrieved_at"),
            "error": "" if records else "standings payload parsed but no W/L entries found (shape changed?)"}

# Candidate weather cities/stations. KNYC verified live 2026-12-25 (Central
# Park ASOS via fetch tool). Others are standard METAR station IDs stated as
# candidates — each snapshot logs ok/error per city, never assumed.
WEATHER_STATIONS = [
    {"city": "New York", "lat": 40.7128, "lon": -74.0060, "station": "KNYC"},
    {"city": "Chicago", "lat": 41.8781, "lon": -87.6298, "station": "KORD"},
    {"city": "Los Angeles", "lat": 34.0522, "lon": -118.2437, "station": "KLAX"},
    {"city": "Denver", "lat": 39.7392, "lon": -104.9903, "station": "KDEN"},
    {"city": "Miami", "lat": 25.7617, "lon": -80.1918, "station": "KMIA"},
    {"city": "Dallas", "lat": 32.7767, "lon": -96.7970, "station": "KDFW"},
    {"city": "Houston", "lat": 29.7604, "lon": -95.3698, "station": "KIAH"},
    {"city": "San Francisco", "lat": 37.7749, "lon": -122.4194, "station": "KSFO"},
]

def nws_observation(station_id: str) -> dict:
    url = f"https://api.weather.gov/stations/{station_id}/observations/latest"
    rec = fetch_json(url, f"NWS observation {station_id}")
    out = {"ok": False, "station": station_id, "source_url": url,
           "retrieved_at": rec.get("retrieved_at"), "error": rec.get("error", "")}
    if rec.get("ok"):
        props = ((rec["data"] or {}).get("properties") or {})
        def _v(k):
            c = props.get(k) or {}
            return c.get("value") if isinstance(c, dict) else None
        out.update({"ok": True, "station_name": props.get("stationName"),
                    "observed_at": props.get("timestamp"), "temp_c": _v("temperature"),
                    "dewpoint_c": _v("dewpoint"), "wind_dir_deg": _v("windDirection"),
                    "wind_kmh": _v("windSpeed"), "wind_gust_kmh": _v("windGust"),
                    "humidity_pct": _v("relativeHumidity"), "pressure_pa": _v("barometricPressure"),
                    "raw_metar": props.get("rawMessage")})
    return out

def snapshot_weather(forecast_path: Path, obs_path: Path, stations=None) -> dict:
    """Append one forecast snapshot + latest observation per candidate city."""
    stations = stations or WEATHER_STATIONS
    log, fc_added, obs_added = [], 0, 0
    for s in stations:
        fc = nws_forecast(s["lat"], s["lon"])
        periods = []
        for p in fc.get("periods_seen") or []:
            periods.append({"name": p.get("name"), "startTime": p.get("startTime"),
                            "endTime": p.get("endTime"), "temperature": p.get("temperature"),
                            "temperatureUnit": p.get("temperatureUnit"),
                            "windSpeed": p.get("windSpeed"), "windDirection": p.get("windDirection"),
                            "probabilityOfPrecipitation": ((p.get("probabilityOfPrecipitation") or {}).get("value")),
                            "shortForecast": p.get("shortForecast")})
        row = {"city": s["city"], "station": s["station"], "lat": s["lat"], "lon": s["lon"],
               "retrieved_at": fc.get("retrieved_at") or now_iso(), "source_url": fc.get("source_url", ""),
               "ok": bool(periods), "error": fc.get("error", ""), "periods": periods}
        append_jsonl(forecast_path, row)
        fc_added += 1
        log.append({"label": f"NWS forecast {s['city']}", "ok": row["ok"], "retrieved_at": row["retrieved_at"],
                    "source_url": row["source_url"], "error": row["error"]})
        obs = nws_observation(s["station"])
        append_jsonl(obs_path, obs)
        obs_added += 1
        log.append({"label": f"NWS obs {s['station']} {s['city']}", "ok": obs.get("ok"),
                    "retrieved_at": obs.get("retrieved_at"), "source_url": obs.get("source_url", ""),
                    "error": obs.get("error", "")})
    return {"forecasts_added": fc_added, "observations_added": obs_added, "log": log}

def _iso_epoch(s):
    try:
        return int(datetime.fromisoformat(str(s).replace("Z", "+00:00")).timestamp())
    except Exception:
        return None

def _leading_int(x):
    try:
        return int(str(x).split()[0])
    except Exception:
        return None

REVISION_THRESHOLDS = {"temp_f": 2, "wind_mph": 10, "precip_pct": 20}

def diff_forecast_revisions(snapshots: list[dict]) -> list[dict]:
    """Detect forecast REVISIONS between consecutive snapshots per city,
    matching periods by startTime. Thresholds documented in REVISION_THRESHOLDS."""
    by_city: dict[str, list] = {}
    for s in snapshots or []:
        if s.get("city") and s.get("periods"):
            by_city.setdefault(s["city"], []).append(s)
    events = []
    for city, snaps in by_city.items():
        snaps.sort(key=lambda r: r.get("retrieved_at", ""))
        for prev, cur in zip(snaps, snaps[1:]):
            prev_map = {p.get("startTime"): p for p in prev.get("periods") or []}
            new_epoch = _iso_epoch(cur.get("retrieved_at"))
            for p in cur.get("periods") or []:
                q = prev_map.get(p.get("startTime"))
                if not q:
                    continue
                td = (p.get("temperature") - q.get("temperature")) if (p.get("temperature") is not None and q.get("temperature") is not None) else None
                wd = None
                pw, cw = _leading_int(q.get("windSpeed")), _leading_int(p.get("windSpeed"))
                if pw is not None and cw is not None:
                    wd = cw - pw
                pp, cp = q.get("probabilityOfPrecipitation"), p.get("probabilityOfPrecipitation")
                pd = (cp - pp) if (pp is not None and cp is not None) else None
                changes = []
                if td is not None and abs(td) >= REVISION_THRESHOLDS["temp_f"]: changes.append(f"temp {td:+}F")
                if wd is not None and abs(wd) >= REVISION_THRESHOLDS["wind_mph"]: changes.append(f"wind {wd:+}mph")
                if pd is not None and abs(pd) >= REVISION_THRESHOLDS["precip_pct"]: changes.append(f"precip {pd:+}pp")
                if changes:
                    events.append({"city": city, "period_start": p.get("startTime"),
                                   "prev_retrieved_at": prev.get("retrieved_at"),
                                   "new_retrieved_at": cur.get("retrieved_at"), "new_ts_epoch": new_epoch,
                                   "temp_delta_f": td, "wind_delta_mph": wd, "precip_delta_pp": pd,
                                   "changes": changes})
    return sorted(events, key=lambda e: (e.get("new_ts_epoch") or 0))

WEATHER_TICKER_PREFIXES = ("KXHIGH", "KXLOW", "KXRAIN", "KXSNOW", "KXTEMP", "KXWIND")

def align_revisions_to_prices(revisions: list[dict], price_rows: list[dict],
                              window_seconds: int = 3600, sharp_usd: float = cfg.SHARP_MOVE_USD) -> list[dict]:
    """Exploratory alignment: for each revision, per weather-ticker price
    range (max-min) within ±window; flagged when range >= sharp_usd.
    City-to-ticker mapping is manual (Kalshi series names carry the city);
    this flags co-movement windows for review, it does not prove causation."""
    by_ticker: dict[str, list] = {}
    for r in price_rows or []:
        t = r.get("ticker") or ""
        if not any(t.startswith(p) for p in WEATHER_TICKER_PREFIXES):
            continue
        p = r.get("price_usd") or r.get("yes_mid") or r.get("price")
        if r.get("ts") is not None and p is not None:
            try: by_ticker.setdefault(t, []).append((int(r["ts"]), float(p)))
            except Exception: pass
    out = []
    for rev in revisions or []:
        ts = rev.get("new_ts_epoch")
        if ts is None:
            continue
        flagged = []
        for ticker, pts in sorted(by_ticker.items()):
            win = [p for t0, p in pts if abs(t0 - ts) <= window_seconds]
            if len(win) >= 2:
                rng = round(max(win) - min(win), 4)
                if rng >= sharp_usd:
                    flagged.append({"ticker": ticker, "range_usd": rng, "n_in_window": len(win)})
        out.append({**rev, "window_seconds": window_seconds, "flagged_tickers": flagged,
                    "any_flag": bool(flagged)})
    return out
