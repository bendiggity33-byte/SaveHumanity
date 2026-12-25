"""collector — live re-verification of the arena table + endpoint registry.

Designed to run BOTH in GitHub Actions (full egress) and in the sandbox
(ESPN/Wikipedia/Nominatim unreachable via direct curl). When the network is
unavailable it records graceful failure records — it never fabricates data.

Checks performed when online:
  1. Each ESPN anchor team endpoint still reports the same venue name.
  2. Each cross-check venue's Wikipedia REST summary coordinates still agree
     with the table (<= 250 m tolerance, generous for source drift).
  3. Registry endpoints still respond (HEAD-ish GET with small payloads).

The result is a verification record JSON under data/generated/.
"""
from __future__ import annotations

import json
import os
import time
import urllib.request

PKG_DIR = os.path.dirname(os.path.abspath(__file__))
GENERATED = os.path.join(PKG_DIR, "data", "generated")

_UA = ("SaveHumanity-sh_14e309be-verification/1.0 "
       "(GitHub Actions research bot; contact via repo)")


def _get(url: str, timeout: int = 15) -> tuple[bool, str]:
    """Tiny GET returning (ok, body). Never raises."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": _UA,
                                                   "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read(200000).decode("utf-8", "replace")
            return True, body
    except Exception as exc:  # noqa: BLE001 — recorded, never fatal
        return False, f"{type(exc).__name__}: {exc}"


def _slow_iter(items, delay=1.1):
    for it in items:
        yield it
        time.sleep(delay)


def venue_matches(full_name: str, expected: str) -> bool:
    """ESPN venue fullName often appends the city ('X (Houston)')."""
    return (full_name or "").split(" (")[0].strip() == expected


def check_anchors(online_needed: int = 5) -> list[dict]:
    """Re-verify ESPN team->venue anchors (site API)."""
    from . import arena_table  # noqa: PLC0415 — local import keeps pkg import IO-free
    results = []
    anchors = [
        ("basketball", "nba", 10, "HOU", "Toyota Center"),
        ("basketball", "nba", 21, "PHX", "Mortgage Matchup Center"),
        ("football", "nfl", 4, "CIN", "Paycor Stadium"),
        ("football", "nfl", 8, "DET", "Ford Field"),
        ("football", "nfl", 34, "HOU-NFL", "Reliant Stadium"),
    ]
    for sport, league, team_id, label, expected in _slow_iter(anchors):
        url = (f"https://site.api.espn.com/apis/site/v2/sports/{sport}/"
               f"{league}/teams/{team_id}")
        ok, body = _get(url)
        rec = {"check": "espn-anchor", "label": label, "url": url,
               "ok": ok}
        if ok:
            try:
                venue = json.loads(body)["team"]["franchise"]["venue"]
                rec["venue_full_name"] = venue.get("fullName")
                rec["venue_id"] = venue.get("id")
                # ESPN fullName often appends the city, e.g.
                # 'Toyota Center (Houston)' — prefix match, not equality.
                full = (venue.get("fullName") or "")
                rec["matches_table"] = venue_matches(full, expected)
            except (ValueError, KeyError) as exc:
                rec["ok"] = False
                rec["error"] = f"parse: {exc}"
        else:
            rec["error"] = body[:300]
        results.append(rec)
    return results


def check_cross_checks() -> list[dict]:
    """Re-verify Wikipedia REST coordinates against the table."""
    from . import arena_table  # noqa: PLC0415
    results = []
    titles = {r[11]: r for r in arena_table.ROWS if r[11]}
    for title, row in _slow_iter(sorted(titles.items())):
        url = (f"https://en.wikipedia.org/api/rest_v1/page/summary/"
               f"{title.replace(' ', '_')}")
        ok, body = _get(url)
        rec = {"check": "wikipedia-cross", "venue": row[3], "url": url,
               "ok": ok}
        if ok:
            try:
                coords = json.loads(body)["coordinates"]
                d = arena_table.haversine_m(row[6], row[7],
                                            coords["lat"], coords["lon"])
                rec["delta_m"] = round(d)
                rec["within_250m"] = d <= 250
            except (ValueError, KeyError) as exc:
                rec["ok"] = False
                rec["error"] = f"parse: {exc}"
        else:
            rec["error"] = body[:300]
        results.append(rec)
    return results


def check_registry(limit: int = 6) -> list[dict]:
    """Spot-check that the probed endpoints still respond."""
    from . import espn_registry  # noqa: PLC0415
    results = []
    live = [e for e in espn_registry.ENTRIES
            if e["status"] == "verified-ok"][:limit]
    for e in _slow_iter(live):
        url = (e["url"].replace("{id}", "10").replace("{year}", "2027")
               .replace("{title}", "Toyota_Center")
               .replace("{venue+city}", "Toyota+Center+Houston"))
        if "venues/{id}" in e["url"]:
            # Venue ids differ from team ids (Toyota Center = 1394).
            url = e["url"].replace("{id}", "1394")
        ok, body = _get(url, timeout=20)
        results.append({"check": "registry-probe", "id": e["id"], "url": url,
                        "responds": ok,
                        "bytes": len(body) if ok else 0,
                        "error": None if ok else body[:200]})
    return results


def summarize(record: dict) -> dict:
    """Count passed checks per type (anchors/crosses/probes have
    different pass keys — a probe passes when it responds)."""
    anchor_ok = [r for r in record["espn_anchors"]
                 if r.get("ok") and r.get("matches_table")]
    cross_ok = [r for r in record["wikipedia_cross_checks"]
                if r.get("ok") and r.get("within_250m")]
    probe_ok = [r for r in record["registry_probes"] if r.get("responds")]
    return {
        "checks": (len(record["espn_anchors"])
                   + len(record["wikipedia_cross_checks"])
                   + len(record["registry_probes"])),
        "passed": len(anchor_ok) + len(cross_ok) + len(probe_ok),
        "network_reachable": any(r.get("ok")
                                 for r in record["espn_anchors"]),
    }


def run_all() -> dict:
    record = {
        "session": "arena-14e309be-savehumanity",
        "ran_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "environment": ("github-actions" if os.environ.get("GITHUB_ACTIONS")
                        == "true" else "sandbox"),
        "espn_anchors": check_anchors(),
        "wikipedia_cross_checks": check_cross_checks(),
        "registry_probes": check_registry(),
    }
    record["summary"] = summarize(record)
    if not record["summary"]["network_reachable"]:
        record["note"] = ("Network unreachable from this environment — "
                          "failures recorded, nothing fabricated (see "
                          "limitations LIM-SPORTS-EGRESS).")
    os.makedirs(GENERATED, exist_ok=True)
    from . import uids  # noqa: PLC0415
    name = uids.unique_name("live-verification-record", ".json",
                            kind="record")
    path = os.path.join(GENERATED, name)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(record, fh, indent=1)
    record["path"] = path
    return record
