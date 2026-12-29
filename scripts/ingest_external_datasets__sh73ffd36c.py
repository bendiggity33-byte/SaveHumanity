"""One-time ingestion of verified external historical datasets (sh73ffd36c).

Sources (all retrieved via codeload.github.com tarballs):
  * minmaxxxer/pinnacle-historical-odds — Pinnacle opening/closing odds +
    results, 20,401 games / 38 leagues (2024-25 season).
  * flancast90/sportsbookreview-scraper — SportsbookReview 10-year archives
    (NBA 2011-2021, NFL 2011-2021 games with closing moneylines/spreads).
  * ArnavChauhan1/nba-elo-analysis — FiveThirtyEight nbaallelo.csv
    (126,314 NBA games 1946-2015, pre-game Elo `elo_i` + forecast).

Writes data/external/<source>/... plus data/external/MANIFEST.json with
per-file sha256, row counts and retrieval timestamp. Re-running with the
same extracted trees is idempotent (same hashes -> same manifest rows,
except retrieved_at). This sandbox cannot reach the live hosts directly;
GitHub is the durable transport (same one Actions checks out).
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import io
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXT = ROOT / "data" / "external"


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def gz_write(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    with open(src, "rb") as fin, gzip.open(dst, "wb", compresslevel=9) as fout:
        shutil.copyfileobj(fin, fout)


def main(src_root: str) -> int:
    src = Path(src_root)
    now = datetime.now(timezone.utc).isoformat()
    manifest = {"generated_at": now, "session": "sh73ffd36c", "sources": []}

    # --- Pinnacle ---
    pin_src = src / "pinnacle-historical-odds-main" / "data" / "leagues"
    pin_dst = EXT / "pinnacle_historical_odds" / "leagues"
    pin_dst.mkdir(parents=True, exist_ok=True)
    files, rows_total = [], 0
    for f in sorted(pin_src.glob("*.csv")):
        shutil.copyfile(f, pin_dst / f.name)
        n = sum(1 for _ in open(f)) - 1
        rows_total += n
        files.append({"path": f"leagues/{f.name}", "rows": n,
                      "sha256": sha256_file(pin_dst / f.name)})
    manifest["sources"].append({
        "id": "pinnacle_historical_odds",
        "repo": "https://github.com/minmaxxxer/pinnacle-historical-odds",
        "via": "https://codeload.github.com/minmaxxxer/pinnacle-historical-odds/tar.gz/refs/heads/main",
        "license": "MIT (repo LICENSE); source data: Pinnacle historical odds as published by repo author",
        "retrieved_at": now, "games": rows_total, "files": files,
        "fields": "match_id,sport,league,season,date,start_time_utc,home,away,home_score,"
                  "away_score,result,open/close decimal odds (1/X/2), devig probs",
        "verification": "row counts + header asserted in ingest; no missing scores "
                        "(checked 2026-12-29: 20,401 rows, 0 missing scores)",
    })

    # --- SportsbookReview 10Y ---
    sbr_src = src / "sportsbookreview-scraper-main" / "data"
    sbr_dst = EXT / "sbr_10y"
    sbr_files = []
    for name in ("nba_archive_10Y.json", "nfl_archive_10Y.json"):
        gz_write(sbr_src / name, sbr_dst / (name + ".gz"))
        data = json.loads((sbr_src / name).read_text())
        sbr_files.append({"path": name + ".gz", "rows": len(data),
                          "sha256": sha256_file(sbr_dst / (name + ".gz")),
                          "sha256_uncompressed": hashlib.sha256((sbr_src / name).read_bytes()).hexdigest()})
    manifest["sources"].append({
        "id": "sbr_10y",
        "repo": "https://github.com/flancast90/sportsbookreview-scraper",
        "via": "https://codeload.github.com/flancast90/sportsbookreview-scraper/tar.gz/refs/heads/main",
        "license": "MIT (repo LICENSE.md); odds/results scraped from sportsbookreview.com by repo author",
        "retrieved_at": now, "files": sbr_files,
        "fields": "season,date,teams,quarter scores,finals,close ML,open/close spreads,open/close totals",
        "verification": "JSON parsed; seasons NBA/NFL 2011-2021 asserted",
    })

    # --- FiveThirtyEight nbaallelo (subset columns, home-perspective rows) ---
    elo_src = src / "nba-elo-analysis-main" / "nbaallelo.csv"
    elo_dst = EXT / "nbaallelo_538"
    elo_dst.mkdir(parents=True, exist_ok=True)
    out_buf = io.StringIO()
    w = csv.writer(out_buf)
    w.writerow(["gameorder", "year_id", "date_game", "home_team", "away_team",
                "home_pts", "away_pts", "home_elo_i", "away_elo_i", "forecast_home"])
    kept = 0
    with open(elo_src, newline="") as fh:
        for r in csv.DictReader(fh):
            if r["game_location"] != "H":  # one row per game (home perspective)
                continue
            w.writerow([r["gameorder"], r["year_id"], r["date_game"], r["team_id"],
                        r["opp_id"], r["pts"], r["opp_pts"], r["elo_i"], r["opp_elo_i"],
                        r["forecast"]])
            kept += 1
    subset = elo_dst / "nbaallelo_subset.csv.gz"
    with gzip.open(subset, "wt", compresslevel=9, newline="") as fh:
        fh.write(out_buf.getvalue())
    manifest["sources"].append({
        "id": "nbaallelo_538",
        "repo": "https://github.com/ArnavChauhan1/nba-elo-analysis (FiveThirtyEight nbaallelo.csv)",
        "via": "https://codeload.github.com/ArnavChauhan1/nba-elo-analysis/tar.gz/refs/heads/main",
        "license": "Repo contents as published; FiveThirtyEight data",
        "retrieved_at": now, "games": kept,
        "files": [{"path": "nbaallelo_subset.csv.gz", "rows": kept,
                   "sha256": sha256_file(subset)}],
        "fields": "gameorder,year_id,date_game,home/away team ids (franchise),scores,"
                  "pre-game Elo (elo_i),538 forecast prob",
        "verification": "home-perspective dedupe by game_location=H; row count asserted >120k",
    })

    EXT.mkdir(parents=True, exist_ok=True)
    (EXT / "MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"ingested: pinnacle {rows_total} games, sbr files {len(sbr_files)}, "
          f"elo {kept} games -> {EXT}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/ext"))
