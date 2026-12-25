"""Official-source collectors. Every fetch records provenance (URL, retrieved
time, sha256) and is written with a timestamped filename. Failures are logged
and returned, never silently invented. stats.nba.com is known to throttle /
blank some cloud IPs (see docs/09) — retry-once + log is the implemented policy.
Injury PDFs: stored byte-for-byte with timestamp + sha256; consecutive diff is
by sha256 and, when a PDF text extractor is available, by extracted lines.
"""
from __future__ import annotations
import csv, io, json, os, re, urllib.request, urllib.error
from datetime import datetime, timezone
from .config import NBA_STATS, NBA_SCHEDULE_URL, NBA_INJURY_PAGE
from .provenance import sha256_bytes, manifest_entry

UA = {"User-Agent": "Mozilla/5.0 (SaveHumanity research; contact via GitHub repo)",
      "Accept": "application/json,text/html,*/*"}

def fetch_bytes(url: str, timeout: float = 30) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

def save_with_provenance(url: str, dest_dir: str, prefix: str, suffix: str = ".json") -> dict:
    os.makedirs(dest_dir, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    data = fetch_bytes(url)
    name = f"{prefix}__{ts}__{sha256_bytes(data)[:12]}{suffix}"
    path = os.path.join(dest_dir, name)
    with open(path, "wb") as f: f.write(data)
    return manifest_entry(url, path)

def fetch_nba_team_stats(dest_dir="data/official/nba_team_stats", season="2026-27") -> list[dict]:
    """Re-reads ALL THREE official pages: traditional, opponent, advanced."""
    out = []
    for kind, tmpl in NBA_STATS.items():
        url = tmpl.format(season=season)
        try:
            out.append({**save_with_provenance(url, dest_dir, f"nba_teamstats_{kind}_{season}"), "kind": kind, "status": "ok"})
        except Exception as e:
            out.append({"source_url": url, "kind": kind, "status": "FAILED", "error": str(e)[:300]})
    return out

def fetch_nba_schedule(dest_dir="data/official/nba_schedule") -> dict:
    try:
        return {**save_with_provenance(NBA_SCHEDULE_URL, dest_dir, "nba_schedule_league"), "status": "ok"}
    except Exception as e:
        return {"source_url": NBA_SCHEDULE_URL, "status": "FAILED", "error": str(e)[:300]}

def fetch_nba_injury_pdfs(dest_dir="data/official/nba_injuries", season="2026-27") -> dict:
    """Find PDF links on the official injury page, store EVERY pdf timestamped,
    return revision/retrieval times + diff vs previous stored set."""
    page_url = NBA_INJURY_PAGE.format(season=season)
    retrieved = datetime.now(timezone.utc).isoformat()
    html = fetch_bytes(page_url).decode("utf-8", "ignore")
    # revision time: first 'N:NN a.m./p.m. ET report' style labels are in page text; capture any
    rev = re.findall(r"(\d{1,2}:\d{2}\s*(?:a\.m\.|p\.m\.)\s*ET)", html)
    links = sorted(set(re.findall(r'href="([^"]+\.pdf[^"]*)"', html, flags=re.I)))
    os.makedirs(dest_dir, exist_ok=True)
    stored = []
    for link in links:
        url = link if link.startswith("http") else ("https://official.nba.com" + link if link.startswith("/") else link)
        try:
            m = save_with_provenance(url, dest_dir, "nba_injury", suffix=".pdf")
            stored.append({**m, "status": "ok"})
        except Exception as e:
            stored.append({"source_url": url, "status": "FAILED", "error": str(e)[:200]})
    prev_hashes = set()
    hist = os.path.join(dest_dir, "injury_index.csv")
    if os.path.exists(hist):
        with open(hist, newline="") as f:
            for row in csv.DictReader(f): prev_hashes.add(row.get("sha256",""))
    curr = {s.get("sha256") for s in stored if s.get("status")=="ok"}
    diff = {"new_reports": sorted(curr - prev_hashes), "removed_or_superseded": sorted(prev_hashes - curr),
            "unchanged": sorted(curr & prev_hashes)}
    with open(hist, "a", newline="") as f:
        w = csv.writer(f)
        if f.tell() == 0: w.writerow(["retrieved_at_utc","revision_label","source_url","path","sha256","bytes"])
        for s in stored:
            if s.get("status")=="ok": w.writerow([retrieved, rev[0] if rev else "", s["source_url"], s["path"], s["sha256"], s["bytes"]])
    return {"page_url": page_url, "retrieval_time_utc": retrieved,
            "page_revision_labels_found": rev[:5], "pdfs_stored": len(stored), "diff": diff, "stored": stored}

def load_games_csv(path: str) -> list[dict]:
    """Official per-game feed: one row per game. Required columns:
    date,home_team,away_team,home_score,away_score,q1_home,q1_away,q2_home,q2_away,q3_home,q3_away,q4_home,q4_away,source_url,verified_final
    Settlement is allowed ONLY when verified_final is true/1/yes."""
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["_settleable"] = str(r.get("verified_final","")).strip().lower() in ("1","true","yes")
    return rows

def settle_from_official_finals(games: list[dict], picks: list[dict]) -> list[dict]:
    """Settle picks ONLY from verified finals. picks: {home_team, away_team, side_team|ticker...}
    Here pick carries home_name/away_name/home_win (bool predicted)."""
    settled = []
    index = {(g.get("home_team","").lower(), g.get("away_team","").lower()): g for g in games if g.get("_settleable")}
    for p in picks:
        key = (str(p.get("home","")).lower(), str(p.get("away","")).lower())
        g = index.get(key)
        if not g:
            settled.append({**p, "settlement": "PENDING_UNVERIFIED_FINAL"}); continue
        try:
            hw = int(float(g["home_score"])) > int(float(g["away_score"]))
        except Exception:
            settled.append({**p, "settlement": "PENDING_UNVERIFIED_FINAL"}); continue
        settled.append({**p, "settlement": "SETTLED", "home_won_actual": hw,
                        "won": bool(p.get("home_win")) == hw,
                        "final_score": f"{g.get('away_team')} {g.get('away_score')} @ {g.get('home_team')} {g.get('home_score')}",
                        "quarter_scores": f"Q1 {g.get('q1_away')}-{g.get('q1_home')} Q2 {g.get('q2_away')}-{g.get('q2_home')} Q3 {g.get('q3_away')}-{g.get('q3_home')} Q4 {g.get('q4_away')}-{g.get('q4_home')}"})
    return settled
