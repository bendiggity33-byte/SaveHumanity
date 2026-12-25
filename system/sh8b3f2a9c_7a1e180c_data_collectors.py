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

def http_get(url: str, timeout=15, binary=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
        return data if binary else data.decode("utf-8", errors="replace")

def fetch_json(url: str, source_label: str) -> dict:
    rec = {"source_url": url, "source_label": source_label, "retrieved_at": now_iso(), "ok": False}
    try:
        rec["data"] = json.loads(http_get(url))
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

def age_hours(retrieved_iso: str | None) -> float | None:
    if not retrieved_iso: return None
    try:
        t = datetime.fromisoformat(str(retrieved_iso).replace("Z", "+00:00"))
        return (datetime.now(timezone.utc) - t).total_seconds() / 3600.0
    except Exception:
        return None
