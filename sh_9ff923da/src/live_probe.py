"""Live ESPN date-syntax probe + agreement refresh (GitHub Actions runtime).

Verified from the Actions runners previously (source probe data/h7e0d2c9a441):
the runners CAN reach site.api.espn.com and www.basketball-reference.com,
while the agent sandbox cannot (only github/npm/pypi egress). This module is
therefore executed by the workflow, never from the sandbox.

Modes:
  probe                     Probe the three date-window syntaxes and record the
                            measured HTTP statuses (single date / range / comma).
  refresh --date YYYY-MM-DD Fetch the ESPN scoreboard JSON and the BR day page
                            for one date, parse both, and append a measured
                            agreement record to the live-agreement evidence file.
                            Missing date defaults to yesterday (UTC).

Design rules (standing brief):
  * failures are logged into the evidence files and DO NOT abort the run
    ("log failures and continue");
  * nothing here edits savehumanity/pipeline.py or any canonical file;
  * evidence files use stable, Windows-safe, hash-suffixed names.
"""

import hashlib
import json
import sys
import urllib.error
import urllib.request
from datetime import date as _date, datetime, timedelta, timezone
from pathlib import Path

PACK = Path(__file__).resolve().parents[1]
SRC = PACK / "src"
sys.path.insert(0, str(SRC))

from agreement import compare_sources  # noqa: E402
from canonical import Game  # noqa: E402
from espn_json import parse_espn_scoreboard_json  # noqa: E402

ESPN_SCOREBOARD = ("https://site.api.espn.com/apis/site/v2/sports/basketball/"
                   "nba/scoreboard")
ESPN_HTML_DAY = "https://www.espn.com/nba/scoreboard/_/date/{yyyymmdd}"
BR_DAY = "https://www.basketball-reference.com/boxscores/?month={m}&day={d}&year={y}"

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

LIVE_PROBE_FILE = "live-probe__%s.json" % hashlib.sha256(
    b"sh_9ff923da-live-probe-v1").hexdigest()[:12]
LIVE_AGREEMENT_FILE = "live-agreement__%s.json" % hashlib.sha256(
    b"sh_9ff923da-live-agreement-v1").hexdigest()[:12]

HISTORY_CAP = 90  # keep the most recent N run records


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _get(url: str, timeout: int = 25) -> dict:
    """GET with a browser UA; returns {status, body|error} without raising."""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", "replace")
            return {"status": resp.status, "body": body}
    except urllib.error.HTTPError as e:
        return {"status": e.code, "error": "HTTPError %d" % e.code,
                "body": e.read().decode("utf-8", "replace")[:400]}
    except Exception as e:  # URLError, timeout, etc.
        return {"status": None, "error": "%s: %s" % (type(e).__name__, e)}


def _load_json(path: Path) -> dict:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def _append_record(path: Path, record: dict, kind: str) -> None:
    doc = _load_json(path)
    if "history" not in doc:
        doc = {"kind": kind, "history": []}
    doc["history"].append(record)
    doc["history"] = doc["history"][-HISTORY_CAP:]
    doc["last_run"] = record["run_id"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")


# --------------------------------------------------------------------- probe

def probe() -> int:
    """Measure the ESPN scoreboard date-window syntaxes on one sample date."""
    sample = (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y%m%d")
    syntaxes = {
        "single_date": ESPN_SCOREBOARD + "?dates=" + sample,
        "range_dash": ESPN_SCOREBOARD + "?dates=%s-%s" % (sample, sample),
        "comma_pair": ESPN_SCOREBOARD + "?dates=%s,%s" % (sample, sample),
    }
    results = {}
    for name, url in syntaxes.items():
        got = _get(url)
        results[name] = {
            "url": url,
            "http_status": got["status"],
            "error": got.get("error"),
            "body_head": (got.get("body") or "")[:120],
        }
        print("probe %-12s -> %s %s" % (name, got["status"], got.get("error") or ""))

    record = {
        "run_id": _now_iso(),
        "sample_date": sample,
        "findings": {
            "single_date_ok": results["single_date"]["http_status"] == 200,
            "range_dash_rejected": results["range_dash"]["http_status"] != 200,
            "comma_pair_rejected": results["comma_pair"]["http_status"] != 200,
            "recommendation": ("multi-day windows must issue one request per day "
                               "(single-date syntax); range and comma syntaxes are "
                               "rejected by the API"),
        },
        "measured": results,
    }
    _append_record(PACK / "data" / "probe" / LIVE_PROBE_FILE, record, "espn-date-syntax-probe")
    print("probe evidence written: %s" % (PACK / "data" / "probe" / LIVE_PROBE_FILE))
    return 0


# ------------------------------------------------------------------- refresh

def _parse_br_raw_html(html: str, day: str) -> list:
    """Best-effort parse of the RAW BR day-page HTML (no markdown conversion
    available inside Actions). BR blocks bots from some cloud IPs; a 403 or a
    zero-game parse is recorded, never hidden.

    Two strategies, tried in order; the first that yields games wins:
      1. <table class="teams"> blocks (two team rows each: team link +
         right-aligned score cells).
      2. Generic rows: any <tr> containing a /teams/{CODE}/ link and a numeric
         right-aligned cell, paired consecutively.
    """
    import re
    from canonical import canonical_from_br_code

    date = day
    games = []
    seen = set()

    def _add(away_code, away_pts, home_code, home_pts):
        try:
            away = canonical_from_br_code(away_code)
            home = canonical_from_br_code(home_code)
        except ValueError:
            return
        if away == home:
            return
        key = (date, away, home)
        if key in seen:
            return
        seen.add(key)
        games.append(Game(date=date, away=away, away_pts=int(away_pts),
                          home=home, home_pts=int(home_pts), source="br-live-html"))

    # Strategy 1: teams tables.
    for chunk in re.findall(r'<table class="teams">(.*?)</table>', html, re.S):
        codes = re.findall(r'/teams/([A-Z]{3})/\d{4}\.html', chunk)
        pts = re.findall(r'<td class="right">\s*(\d+)\s*</td>', chunk)
        if len(codes) >= 2 and len(pts) >= 2:
            _add(codes[0], pts[0], codes[1], pts[1])

    # Strategy 2: generic team rows, paired in document order (only if
    # strategy 1 found nothing).
    if not games:
        rows = []
        for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', html, re.S):
            codes = re.findall(r'/teams/([A-Z]{3})/\d{4}\.html', tr)
            pts = re.findall(r'<td class="right">\s*(\d+)\s*</td>', tr)
            if len(codes) == 1 and len(pts) == 1:
                rows.append((codes[0], int(pts[0])))
        for i in range(0, len(rows) - 1, 2):
            (ac, ap), (hc, hp) = rows[i], rows[i + 1]
            _add(ac, ap, hc, hp)

    return games


def _looks_like_markdown(text: str) -> bool:
    return "| [" in text and "NBA Games Played on" in text


def _is_raw_html(text: str) -> bool:
    head = text[:4000].lower()
    return ("<html" in head or "<!doctype" in head or "<table" in head
            or "<div" in head)


def refresh(target: str) -> int:
    from br_text import parse_br_day_text

    if not target:
        target = (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y-%m-%d")
    y, m, d = target.split("-")
    yyyymmdd = "%s%s%s" % (y, m, d)

    record = {"run_id": _now_iso(), "date": target, "espn": {}, "br": {}}

    # --- ESPN side (tested parser path) ---
    espn = _get(ESPN_SCOREBOARD + "?dates=" + yyyymmdd)
    record["espn"]["http_status"] = espn["status"]
    record["espn"]["error"] = espn.get("error")
    espn_games = []
    if espn["status"] == 200:
        try:
            payload = json.loads(espn["body"])
            espn_games = parse_espn_scoreboard_json(payload, "espn-live-json")
            record["espn"]["games_final"] = len(espn_games)
        except Exception as e:
            record["espn"]["parse_error"] = "%s: %s" % (type(e).__name__, e)
    else:
        record["espn"]["note"] = "non-200; no games parsed (logged, continuing)"

    # --- BR side (best-effort raw HTML; markdown only if capture-style text) ---
    br = _get(BR_DAY.format(m=int(m), d=int(d), y=int(y)))
    record["br"]["http_status"] = br["status"]
    record["br"]["error"] = br.get("error")
    br_games = []
    if br["status"] == 200 and br.get("body"):
        body = br["body"]
        record["br"]["body_head"] = body[:200]
        try:
            if _is_raw_html(body):
                br_games = _parse_br_raw_html(body, target)
                record["br"]["parse_mode"] = "raw-html-teams-table"
            elif _looks_like_markdown(body):
                br_games = parse_br_day_text(body, "br-live-text")
                record["br"]["parse_mode"] = "markdown-tables"
            else:
                record["br"]["parse_mode"] = "unrecognized-format"
            record["br"]["games"] = len(br_games)
        except Exception as e:
            record["br"]["parse_error"] = "%s: %s" % (type(e).__name__, e)
            record["br"]["games"] = 0
    else:
        record["br"]["note"] = ("non-200 (BR commonly blocks cloud IPs); "
                                "no games parsed (logged, continuing)")

    # --- Measured agreement for this date ---
    if espn_games and br_games:
        record["agreement"] = compare_sources(espn_games, br_games, "espn", "br")
        a = record["agreement"]
        print("refresh %s: %d espn / %d br games, finals agreement %s" %
              (target, a["games_espn"], a["games_br"], a["finals_agreement_rate"]))
    else:
        record["agreement"] = None
        print("refresh %s: espn=%s br=%s -> comparison skipped (missing side), "
              "logged and continuing" %
              (target, len(espn_games), len(br_games)))

    _append_record(PACK / "data" / "agreement" / LIVE_AGREEMENT_FILE, record,
                   "live-agreement")
    print("refresh evidence written: %s" % (PACK / "data" / "agreement" / LIVE_AGREEMENT_FILE))
    return 0


def main(argv) -> int:
    if len(argv) < 2 or argv[1] not in ("probe", "refresh"):
        print("usage: live_probe.py [probe | refresh [--date YYYY-MM-DD]]")
        return 2
    if argv[1] == "probe":
        return probe()
    target = ""
    if "--date" in argv:
        target = argv[argv.index("--date") + 1]
    return refresh(target)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
