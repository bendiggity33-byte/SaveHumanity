"""Multi-sport coverage expansion (session arena/b03fa88e, 2026-12-29).

Requested coverage: NHL, soccer, tennis, golf, MMA, cricket, boxing, rugby.

What the committed demo DB already carries (title-verified evidence)
---------------------------------------------------------------------
  * NHL      ``KXNHLGAME`` 2-way winner events ("Chicago wins" |
             "Boston wins", 15 events / 30 markets) plus a deep
             period/prop family (KXNHL1P/2P/3P period winners, totals,
             spreads, goalscorer props) under the ``KXNHL`` prefix.
  * Soccer   3-way ``*GAME`` events ("Tie is the result" + two club wins)
             across ~19 league series (Serie A, Bundesliga, LaLiga,
             Liga MX, Portugal, Israel, UAE, Saudi, Scotland, Australia,
             Thailand, Morocco, Malaysia, Hong Kong, EFL ...).
  * Tennis   ITF singles ``KXITFMATCH``/``KXITFWMATCH`` (2-way) and the
             ``KXSIXKINGSMATCH`` exhibition (Zverev/Djokovic), which this
             session mapped out of "Other" in ``config.series_categories``.
  * Cricket  ``KXT20MATCH``/``KXODIMATCH``/``KXWT20MATCH`` 2-way, plus
             ``KXWODIMATCH`` (women's ODI) mapped by this session.
  * Rugby    ``KXPREMMATCH`` (English Premiership rugby union) — new
             "Rugby" category, mapped by this session.
  * Golf / MMA / Boxing — ZERO markets in the demo DB today. Distinctive
    tokens (UFC/GOLF/PGA/BOXING/...) were added to ``config``'s
    ``_TOKEN_CATEGORIES`` so the first such markets classify on arrival.

What this module does (READ-ONLY on the DB — no writes, no orders)
------------------------------------------------------------------
  1. ``MATCH_SERIES``   the evidence-verified table of match-structured
     series (2-way winner / 3-way with tie) that a future slate can use.
  2. ``classify_event`` pure structure classifier: exactly two
     complementary "<X> wins" markets, or exactly three with one tie
     market. Used before anything could ever become a slate row.
  3. ``audit``          per-sport market/series/event/liquidity stats from
     the committed DB, plus the largest remaining "Other" clusters as the
     next evidence wave.
  4. ``render_markdown`` / ``check`` — a reproducible report (the payload
     fingerprint excludes wall-clock and includes the DB sha256, so a DB
     refresh requires regenerating artifacts in the same change — the same
     convention as ``roi_rank__sh6cae3694``).

What this module deliberately does NOT do (the recommendation)
--------------------------------------------------------------
It does NOT add the new sports to ``market_slate.GAME_SERIES_LEAGUE``.
The live slate prices full-game margins with basketball-calibrated
parameters (``MARGIN_SD``, estimator-A team ratings) and requires sourced
club-code maps per league. NHL/tennis/cricket/rugby have neither; soccer
is 3-way, which the slate's two-leg complementary-quote invariant cannot
represent. Wiring them in unchanged would mis-price signals that the
gates then trust — the repo's rule is refuse-rather-than-guess. The path
to a real multi-sport slate (an owner decision, in order):

  1. per-sport margin SDs and estimators (no NBA constants on NHL pucks);
  2. a draw-aware 3-way pricer for soccer (tie market is a distinct YES);
  3. per-league sourced club-code feeds (ESPN-style, hashed provenance);
  4. then extend ``GAME_SERIES_LEAGUE`` sport by sport behind tests.

Also note: none of the eight sports has an official data feed (NBA only),
so even classified signals would stay research-only under the provenance
gates — by design, not by accident.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path

from .config import Config, categorize_series

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / "data" / "savehumanity.db"
DEFAULT_MD = ROOT / "reports" / "SPORTS_COVERAGE__shb03fa88e.md"
DEFAULT_JSON = ROOT / "data" / "sports_coverage__shb03fa88e.json"

# Fields excluded from the content-addressed payload hash (wall-clock only).
VOLATILE_KEYS = ("ran_at_epoch", "ran_at_iso")

# The requested expansion sports and the category label each maps to
# (labels must match ``Config.series_categories`` values).
SPORT_CATEGORIES = {
    "NHL": "NHL",
    "Soccer": "Soccer",
    "Tennis": "Tennis",
    "Cricket": "Cricket",
    "Rugby": "Rugby",
    "Golf": "Golf",
    "MMA": "MMA",
    "Boxing": "Boxing",
}

# Match-structured series verified against the committed demo DB: every
# event of these series carries exactly 2 (2-way winner) or exactly 3
# (3-way with tie) markets. Sports other than the eight requested ones are
# out of scope here and stay where categorize_series puts them.
# Deliberate exclusions (documented, verified):
#   * KXESOCCERGAME  — esports (virtual clubs), already its own category;
#   * period/half/quarter/set-level series (KXNHL1P, KXEPL1H, KXNBA2Q,
#     KXITFSETWINNER ...) — sub-game markets, not full-match slates;
#   * KXDARTSMATCH / KXNLLGAME — single-event series outside the requested
#     sports; left in "Other" until a coverage wave claims them.
MATCH_SERIES: dict[str, dict] = {
    # --- 2-way winner events (one complementary YES market per side) ---
    "KXNHLGAME": {"sport": "NHL", "structure": "2way"},
    "KXITFMATCH": {"sport": "Tennis", "structure": "2way"},
    "KXITFWMATCH": {"sport": "Tennis", "structure": "2way"},
    "KXT20MATCH": {"sport": "Cricket", "structure": "2way"},
    "KXODIMATCH": {"sport": "Cricket", "structure": "2way"},
    "KXWT20MATCH": {"sport": "Cricket", "structure": "2way"},
    "KXWODIMATCH": {"sport": "Cricket", "structure": "2way"},
    "KXPREMMATCH": {"sport": "Rugby", "structure": "2way"},
    # --- 3-way events (two club wins + exactly one tie market) ---
    "KXSERIEAGAME": {"sport": "Soccer", "structure": "3way"},
    "KXBUNDESLIGAGAME": {"sport": "Soccer", "structure": "3way"},
    "KXLALIGAGAME": {"sport": "Soccer", "structure": "3way"},
    "KXLIGAMXGAME": {"sport": "Soccer", "structure": "3way"},
    "KXLIGAPORTUGALGAME": {"sport": "Soccer", "structure": "3way"},
    "KXLIGAPORTUGAL2GAME": {"sport": "Soccer", "structure": "3way"},
    "KXISRNLGAME": {"sport": "Soccer", "structure": "3way"},
    "KXISRPLGAME": {"sport": "Soccer", "structure": "3way"},
    "KXUAEPLGAME": {"sport": "Soccer", "structure": "3way"},
    "KXSAUDIPLGAME": {"sport": "Soccer", "structure": "3way"},
    "KXEFLL1GAME": {"sport": "Soccer", "structure": "3way"},
    "KXEFLL2GAME": {"sport": "Soccer", "structure": "3way"},
    "KXSCOTTISHPREMGAME": {"sport": "Soccer", "structure": "3way"},
    "KXALEAGUEGAME": {"sport": "Soccer", "structure": "3way"},
    "KXALEAGUEWGAME": {"sport": "Soccer", "structure": "3way"},
    "KXTHAIL1GAME": {"sport": "Soccer", "structure": "3way"},
    "KXBOTOLAGAME": {"sport": "Soccer", "structure": "3way"},
    "KXMYSLGAME": {"sport": "Soccer", "structure": "3way"},
    "KXHKPLGAME": {"sport": "Soccer", "structure": "3way"},
}

_WINNER_SUFFIX = " wins"
_TIE_TITLES = {"tie is the result", "game ends in a tie"}


def classify_event(titles: list[str]) -> dict | None:
    """Classify one event's market titles as a match structure.

    Returns ``{"structure": "2way", "sides": [A, B]}`` or
    ``{"structure": "3way", "sides": [A, B], "tie_title": ...}`` — or None
    when the set of titles is not a clean match event (totals ladders,
    props, duplicated sides, wrong arity). Pure: no DB, no clock.
    """
    if not titles:
        return None
    tie_titles = [t for t in titles if (t or "").strip().lower() in _TIE_TITLES]
    winners = [t for t in titles if (t or "").endswith(_WINNER_SUFFIX)]
    sides = [t[: -len(_WINNER_SUFFIX)].strip() for t in winners]
    if tie_titles:
        # 3-way: exactly one tie market and exactly two distinct club wins.
        if len(titles) != 3 or len(tie_titles) != 1 or len(winners) != 2:
            return None
        a, b = sides
        if not a or not b or a == b:
            return None
        return {"structure": "3way", "sides": [a, b],
                "tie_title": tie_titles[0]}
    # 2-way: exactly two complementary winner markets, distinct sides.
    if len(titles) != 2 or len(winners) != 2:
        return None
    a, b = sides
    if not a or not b or a == b:
        return None
    return {"structure": "2way", "sides": [a, b]}


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def payload_fingerprint(payload: dict) -> str:
    """SHA-256 over the payload with wall-clock fields removed.

    Two runs over the same committed database must produce the same
    fingerprint; that is what makes the report reproducible end-to-end.
    """
    scrubbed = {k: v for k, v in payload.items() if k not in VOLATILE_KEYS}
    blob = json.dumps(scrubbed, sort_keys=True, separators=(",", ":"),
                      default=str)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def audit(db_path: Path, cfg: Config | None = None) -> dict:
    """Read-only per-sport coverage audit over the committed demo DB.

    Opens the DB ``mode=ro``; never writes. Everything in the returned
    payload is derived from stored rows and is deterministic (sorted keys,
    no wall-clock beyond the excluded volatile fields).
    """
    cfg = cfg or Config()
    db_path = Path(db_path)
    payload: dict = {
        "report": "SPORTS_COVERAGE",
        "session": "arena/b03fa88e",
        "db_sha256": _sha256_file(db_path) if db_path.exists() else None,
        "ran_at_epoch": time.time(),
        "ran_at_iso": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        rows = conn.execute(
            "SELECT series_ticker, event_ticker, title, close_time, "
            "open_interest, volume FROM markets WHERE source='kalshi_demo'"
        ).fetchall()
    finally:
        conn.close()

    by_series: dict[str, list] = {}
    for s, e, t, close, oi, vol in rows:
        by_series.setdefault(s or "", []).append((e or "", t or "", close, oi, vol))

    counts = {"markets": len(rows), "series": len(by_series)}
    sports: dict[str, dict] = {}
    for sport, category in SPORT_CATEGORIES.items():
        cat_series = sorted(
            s for s in by_series if categorize_series(s, cfg) == category)
        markets = sum(len(by_series[s]) for s in cat_series)
        entry: dict = {
            "category": category,
            "has_markets": markets > 0,
            "markets": markets,
            "series": len(cat_series),
            "series_list": cat_series,
            "events": len({e for s in cat_series for e, *_ in by_series[s]}),
            "open_interest_sum": sum(
                (m[3] or 0) for s in cat_series for m in by_series[s]),
            "volume_sum": sum(
                (m[4] or 0) for s in cat_series for m in by_series[s]),
        }
        # match-structured events for this sport (classifier counts)
        match: dict[str, dict] = {}
        for s in cat_series:
            if s not in MATCH_SERIES or MATCH_SERIES[s]["sport"] != sport:
                continue
            ev_map: dict[str, list[str]] = {}
            for e, t, *_rest in by_series[s]:
                ev_map.setdefault(e, []).append(t)
            ok = bad = 0
            for e in sorted(ev_map):
                if classify_event(ev_map[e]) is not None:
                    ok += 1
                else:
                    bad += 1
            first_ev = sorted(ev_map)[0] if ev_map else ""
            sample = sorted(ev_map.get(first_ev, []))[:3]
            match[s] = {
                "structure": MATCH_SERIES[s]["structure"],
                "events": len(ev_map),
                "markets": len(by_series[s]),
                "events_classified_ok": ok,
                "events_unclassified": bad,
                "sample_event": first_ev,
                "sample_titles": [t[:120] for t in sample],
            }
        entry["match_series"] = match
        sports[sport] = entry

    # Largest remaining "Other" clusters — the evidence queue for the next
    # mapping wave (deterministic: sort by markets desc, then series).
    other = []
    for s in sorted(by_series):
        if categorize_series(s, cfg) != "Other":
            continue
        n = len(by_series[s])
        if n < 5:
            continue
        first_title = sorted(t for _e, t, *_r in by_series[s])[0]
        other.append({"series": s, "markets": n,
                      "sample_title": first_title[:120]})
    other.sort(key=lambda d: (-d["markets"], d["series"]))
    counts["other_markets"] = sum(d["markets"] for d in other)
    counts["other_series_ge5"] = len(other)

    payload["counts"] = counts
    payload["sports"] = sports
    payload["other_top_series"] = other[:12]
    payload["match_series_table"] = {
        s: {"sport": MATCH_SERIES[s]["sport"],
            "structure": MATCH_SERIES[s]["structure"]}
        for s in sorted(MATCH_SERIES)}
    payload["payload_sha256"] = payload_fingerprint(payload)
    return payload


def render_markdown(payload: dict) -> str:
    """Deterministic markdown report — every number comes from `payload`."""
    counts = payload["counts"]
    lines: list[str] = []
    A = lines.append

    A("# Sports Coverage Expansion — NHL, Soccer, Tennis, Golf, MMA, "
      "Cricket, Boxing, Rugby")
    A("")
    A(f"Session: `{payload['session']}` · module: "
      "`savehumanity/multi_sport_slate__shb03fa88e.py` (read-only audit)")
    A("")
    A(f"Payload sha256 `{payload['payload_sha256']}` · DB sha256 "
      f"`{payload['db_sha256']}`")
    A("")
    A("Every number below is recomputed from `data/savehumanity.db` "
      "(`kalshi_demo` rows only) by the module; `--check` verifies the "
      "committed artifacts against a recompute. Wall-clock fields are "
      "excluded from the fingerprint.")
    A("")
    A("## Requested-sport coverage in the demo DB")
    A("")
    A("| Sport | Category | Markets | Series | Events | Match events "
      "(classified OK) |")
    A("|---|---|---:|---:|---:|---:|")
    for sport in SPORT_CATEGORIES:
        s = payload["sports"][sport]
        ok = sum(m["events_classified_ok"] for m in
                 s["match_series"].values())
        A(f"| {sport} | {s['category']} | {s['markets']} | {s['series']} "
          f"| {s['events']} | {ok} |")
    A("")
    gaps = [sp for sp in SPORT_CATEGORIES
            if not payload["sports"][sp]["has_markets"]]
    if gaps:
        A(f"**Coverage gaps: {', '.join(gaps)} — zero markets in the demo "
          "DB today.** Distinctive tokens (UFC/MMA/FIGHT, GOLF/PGA/LPGA, "
          "BOXING/BOUT, RUGBY, TENNIS/ATP/WTA, CRICKET) were added to "
          "`config._TOKEN_CATEGORIES` so the first such markets classify "
          "on arrival instead of landing in \"Other\". No series prefix is "
          "mapped for them yet — that requires title evidence, per repo "
          "convention.")
        A("")
    A("## Match-structured series (evidence table)")
    A("")
    A("Every series below was verified to carry exactly 2 (2-way winner) "
      "or exactly 3 (3-way with tie) markets per event in the committed "
      "DB. This is the table a future multi-sport slate would build from.")
    A("")
    A("| Series | Sport | Structure | Events | Markets | Classified OK | "
      "Unclassified | Example sides |")
    A("|---|---|---|---:|---:|---:|---:|---|")
    for s in sorted(payload["match_series_table"]):
        meta = payload["match_series_table"][s]
        m = payload["sports"][meta["sport"]]["match_series"].get(s, {})
        sides = " / ".join((m.get("sample_titles") or [])[:2]) or "—"
        A(f"| `{s}` | {meta['sport']} | {meta['structure']} "
          f"| {m.get('events', 0)} | {m.get('markets', 0)} "
          f"| {m.get('events_classified_ok', 0)} "
          f"| {m.get('events_unclassified', 0)} | {sides[:100]} |")
    A("")
    A("## Deliberate exclusions")
    A("")
    A("- `KXESOCCERGAME` — esports (virtual clubs); stays \"Esports\".")
    A("- Period/half/quarter/set series (`KXNHL1P`, `KXEPL1H`, `KXNBA2Q`, "
      "`KXITFSETWINNER`, ...) — sub-game markets, not full-match slates.")
    A("- `KXDARTSMATCH`, `KXNLLGAME` — single-event series outside the "
      "requested sports; left in \"Other\" until a wave claims them.")
    A("")
    A("## Largest remaining \"Other\" clusters (next evidence wave)")
    A("")
    A(f"{counts['other_markets']} markets across "
      f"{counts['other_series_ge5']} series (5+ markets each) still "
      "classify as \"Other\". Top clusters:")
    A("")
    A("| Series | Markets | Sample title |")
    A("|---|---:|---|")
    for d in payload["other_top_series"]:
        A(f"| `{d['series']}` | {d['markets']} | {d['sample_title'][:90]} |")
    A("")
    A("## Why these sports are not in the trading slate yet (recommendation)")
    A("")
    A("The live slate (`market_slate.GAME_SERIES_LEAGUE`) prices full-game "
      "margins with basketball-calibrated parameters and requires sourced "
      "club-code maps per league. NHL/tennis/cricket/rugby have neither, "
      "and soccer is 3-way, which the two-leg complementary-quote "
      "invariant cannot represent. Wiring them in unchanged would "
      "mis-price signals the gates then trust. Ordered path (owner "
      "decision):")
    A("")
    A("1. per-sport margin SDs and estimators (no NBA constants on NHL "
      "pucks);")
    A("2. a draw-aware 3-way pricer for soccer (the tie market is its own "
      "YES contract);")
    A("3. per-league sourced club-code feeds (hashed provenance, "
      "refuse-rather-than-guess code splits);")
    A("4. extend `GAME_SERIES_LEAGUE` sport by sport behind tests.")
    A("")
    A("None of the eight sports has an official data feed (NBA only), so "
      "even classified signals stay research-only under the provenance "
      "gates — by design. Demo account only; no real-money orders are "
      "possible in this codebase.")
    A("")
    return "\n".join(lines)


def _write_all(payload: dict, md_path: Path, json_path: Path) -> None:
    md_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.write_text(render_markdown(payload), encoding="utf-8",
                       newline="\n")
    json_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n",
                         encoding="utf-8", newline="\n")


def check(md_path: Path, json_path: Path, db_path: Path) -> int:
    """Recompute from the committed DB and compare with committed artifacts."""
    failures: list[str] = []
    payload = audit(db_path)

    if not json_path.exists():
        failures.append(f"missing {json_path}")
    else:
        committed = json.loads(json_path.read_text(encoding="utf-8"))
        if committed.get("payload_sha256") != payload["payload_sha256"]:
            failures.append(
                f"payload sha256 mismatch: committed "
                f"{committed.get('payload_sha256')} != recomputed "
                f"{payload['payload_sha256']}")

    if not md_path.exists():
        failures.append(f"missing {md_path}")
    elif md_path.read_text(encoding="utf-8") != render_markdown(payload):
        failures.append(f"Markdown mismatch: {md_path}")

    print(f"db sha256    : {payload['db_sha256']}")
    print(f"payload sha256 (numbers only): {payload['payload_sha256']}")
    if failures:
        print("REPRODUCE FAILED:")
        for f in failures:
            print(f"  - {f}")
        print("Regenerate with `python3 -m "
              "savehumanity.multi_sport_slate__shb03fa88e` and commit the "
              "refreshed artifacts in the same change.")
        return 1
    print("REPRODUCE OK: committed artifacts match the committed database.")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Regenerate (or --check) the multi-sport coverage "
                    "report. Read-only on the DB.")
    ap.add_argument("--db", type=Path, default=DEFAULT_DB)
    ap.add_argument("--out-md", type=Path, default=DEFAULT_MD)
    ap.add_argument("--out-json", type=Path, default=DEFAULT_JSON)
    ap.add_argument("--check", action="store_true",
                    help="verify committed artifacts match recomputation; "
                         "exit 1 on drift")
    args = ap.parse_args(argv)

    if args.check:
        return check(args.out_md, args.out_json, args.db)

    payload = audit(args.db)
    _write_all(payload, args.out_md, args.out_json)
    counts = payload["counts"]
    for p in (args.out_md, args.out_json):
        try:
            print(f"wrote {p.resolve().relative_to(ROOT)}")
        except ValueError:
            print(f"wrote {p}")
    print(f"markets={counts['markets']} series={counts['series']} "
          f"payload_sha256={payload['payload_sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
