"""Tests for the sh_9ff923da Tier-B provenance evidence pack.

Runs offline against the captured fixtures (no network). Mirrors the gates the
GitHub Actions workflow runs (pytest sh_9ff923da/tests -q).
"""

import json
import sys
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
FIX = Path(__file__).resolve().parents[1] / "data" / "fixtures"
sys.path.insert(0, str(SRC))

from agreement import compare_sources, games_from_corpus_json  # noqa: E402
from br_text import parse_br_day_text  # noqa: E402
from canonical import (Game, canonical_from_br_code,  # noqa: E402
                       canonical_from_espn_abbrev, canonical_from_espn_slug)
from espn_json import parse_espn_scoreboard_json  # noqa: E402
from espn_text import parse_espn_scoreboard_text  # noqa: E402


def _fixture_text(pattern):
    matches = sorted(FIX.glob(pattern))
    assert len(matches) == 1, "expected exactly one fixture for %r" % pattern
    return matches[0].read_text(encoding="utf-8")


def _fixture_json(pattern):
    return json.loads(_fixture_text(pattern))


# ---------------------------------------------------------------- canonical

def test_canonical_espn_slugs():
    assert canonical_from_espn_slug("bkn") == "BRK"
    assert canonical_from_espn_slug("wsh") == "WAS"
    assert canonical_from_espn_slug("utah") == "UTA"
    assert canonical_from_espn_slug("sa") == "SAS"
    assert canonical_from_espn_slug("gs") == "GSW"
    assert canonical_from_espn_slug("no") == "NOP"
    assert canonical_from_espn_slug("ny") == "NYK"
    assert canonical_from_espn_slug("phx") == "PHO"
    with pytest.raises(ValueError):
        canonical_from_espn_slug("zzz")


def test_canonical_espn_abbrevs():
    assert canonical_from_espn_abbrev("BKN") == "BRK"
    assert canonical_from_espn_abbrev("SA") == "SAS"
    assert canonical_from_espn_abbrev("UTAH") == "UTA"
    assert canonical_from_espn_abbrev("GS") == "GSW"
    assert canonical_from_espn_abbrev("NY") == "NYK"


def test_canonical_br_codes():
    assert canonical_from_br_code("BRK") == "BRK"
    assert canonical_from_br_code("cho") == "CHO"
    with pytest.raises(ValueError):
        canonical_from_br_code("XYZ")


# --------------------------------------------------------------- espn_text

def test_espn_text_gold_day_20261222():
    games = parse_espn_scoreboard_text(_fixture_text("espn-day-20261222*.md"))
    assert len(games) == 3
    by_key = {g.key(): g for g in games}
    tor_was = by_key[("2026-12-22", "TOR", "WAS")]
    assert (tor_was.away_pts, tor_was.home_pts) == (102, 109)
    assert tor_was.away_quarters == [21, 35, 27, 19]
    assert tor_was.home_quarters == [29, 25, 24, 31]
    det_okc = by_key[("2026-12-22", "DET", "OKC")]
    assert (det_okc.away_pts, det_okc.home_pts) == (127, 117)
    assert det_okc.status == "Final"
    dal_gsw = by_key[("2026-12-22", "DAL", "GSW")]
    assert (dal_gsw.away_pts, dal_gsw.home_pts) == (128, 118)
    assert all(g.quarter_sum_ok() for g in games)


def test_espn_text_ot_game():
    games = parse_espn_scoreboard_text(
        _fixture_text("espn-day-20261223-ot-excerpt*.md"))
    assert len(games) == 2
    por_bos = next(g for g in games if (g.away, g.home) == ("POR", "BOS"))
    assert por_bos.status == "Final/OT"
    assert (por_bos.away_pts, por_bos.home_pts) == (104, 107)
    assert por_bos.away_quarters == [31, 20, 15, 24, 14]
    assert por_bos.home_quarters == [29, 11, 28, 22, 17]
    assert por_bos.quarter_sum_ok()
    sas_brk = next(g for g in games if (g.away, g.home) == ("SAS", "BRK"))
    assert (sas_brk.away_pts, sas_brk.home_pts) == (94, 90)


def test_espn_text_rejects_period_count_mismatch():
    bad = """### Friday, December 25, 2026

Final

1

2

3

4

T

- [![x](x)](x)


[Spurs](https://www.espn.com/nba/team/_/name/sa/san-antonio-spurs)


(26-614-2Away)




21



33



94

- [![y](y)](y)


[Knicks](https://www.espn.com/nba/team/_/name/ny/new-york-knicks)


(15-167-8Home)




18



24



91
"""
    with pytest.raises(ValueError):
        parse_espn_scoreboard_text(bad)


# --------------------------------------------------------------- espn_json

def test_espn_json_event_fixture():
    games = parse_espn_scoreboard_json(
        _fixture_json("espn-json-event-20261225-sas-nyk*.json"))
    assert len(games) == 1
    g = games[0]
    assert g.key() == ("2026-12-25", "SAS", "NYK")
    assert (g.away_pts, g.home_pts) == (93, 91)
    assert g.away_quarters == [21, 33, 14, 25]
    assert g.home_quarters == [18, 24, 19, 30]
    assert g.status == "Final"


def test_espn_json_normalizes_utc_date_to_us_game_date():
    from espn_json import us_game_date
    # Late West Coast game: UTC Dec 26 02:00 is a Dec 25 US-evening tip-off.
    assert us_game_date("2026-12-26T02:00Z") == "2026-12-25"
    assert us_game_date("2026-12-26T06:30Z") == "2026-12-25"
    # Early-evening ET game: UTC 00:00 next day is a same-US-date tip-off.
    assert us_game_date("2026-12-24T00:00Z") == "2026-12-23"
    # Afternoon/evening starts stay on the UTC date.
    assert us_game_date("2026-12-25T17:00Z") == "2026-12-25"
    assert us_game_date("2026-12-25T19:30Z") == "2026-12-25"
    assert us_game_date("2026-12-25T22:00Z") == "2026-12-25"
    # Whole-payload check: a 02:00Z event lands on the US game date.
    payload = {
        "events": [{
            "id": "2", "date": "2026-12-26T02:00Z",
            "competitions": [{
                "id": "2",
                "status": {"type": {"name": "STATUS_FINAL", "detail": "Final"}},
                "competitors": [
                    {"homeAway": "home", "team": {"abbreviation": "GS"},
                     "score": "108", "linescores": []},
                    {"homeAway": "away", "team": {"abbreviation": "DEN"},
                     "score": "116", "linescores": []},
                ],
            }],
        }],
    }
    games = parse_espn_scoreboard_json(payload)
    assert games[0].key() == ("2026-12-25", "DEN", "GSW")
    assert (games[0].away_pts, games[0].home_pts) == (116, 108)


def test_espn_json_skips_non_final():
    payload = {
        "events": [{
            "id": "1", "date": "2026-12-25T17:00Z",
            "competitions": [{
                "id": "1",
                "status": {"type": {"name": "STATUS_IN_PROGRESS",
                                    "state": "in", "detail": "Q4 5:23"}},
                "competitors": [
                    {"homeAway": "home", "team": {"abbreviation": "NY"},
                     "score": "80", "linescores": []},
                    {"homeAway": "away", "team": {"abbreviation": "SA"},
                     "score": "82", "linescores": []},
                ],
            }],
        }],
    }
    assert parse_espn_scoreboard_json(payload) == []


# ----------------------------------------------------------------- br_text

def test_br_text_gold_day_20261222():
    games = parse_br_day_text(_fixture_text("br-day-20261222*.md"))
    # Exactly the 3 games; standings tables must not leak into the parse.
    assert len(games) == 3
    by_key = {g.key(): g for g in games}
    dal_gsw = by_key[("2026-12-22", "DAL", "GSW")]
    assert (dal_gsw.away_pts, dal_gsw.home_pts) == (128, 118)
    assert dal_gsw.away_quarters == [34, 32, 37, 25]
    assert dal_gsw.home_quarters == [32, 26, 32, 28]
    det_okc = by_key[("2026-12-22", "DET", "OKC")]
    assert (det_okc.away_pts, det_okc.home_pts) == (127, 117)
    tor_was = by_key[("2026-12-22", "TOR", "WAS")]
    assert (tor_was.away_pts, tor_was.home_pts) == (102, 109)
    assert tor_was.status == "Final"


def test_br_text_day_page_no_games_raises():
    with pytest.raises(ValueError):
        parse_br_day_text("# Some Other Page\n\nnothing here\n")


# -------------------------------------------------------------- agreement

def _mk(date, away, ap, home, hp, aq=None, hq=None):
    return Game(date=date, away=away, away_pts=ap, away_quarters=aq,
                home=home, home_pts=hp, home_quarters=hq, source="t")


def test_agreement_perfect_match():
    a = [_mk("2026-12-20", "WAS", 102, "BRK", 105, [33, 16, 26, 27], [28, 23, 28, 26])]
    b = [_mk("2026-12-20", "WAS", 102, "BRK", 105, [33, 16, 26, 27], [28, 23, 28, 26])]
    r = compare_sources(a, b)
    assert r["games_matched"] == 1
    assert r["finals_compared"] == 2
    assert r["finals_mismatches"] == []
    assert r["finals_agreement_rate"] == 1.0
    assert r["winner_mismatches"] == []
    assert r["quarters_compared"] == 8
    assert r["quarter_mismatches"] == []


def test_agreement_detects_finals_and_winner_mismatch():
    a = [_mk("2026-12-20", "WAS", 102, "BRK", 105)]
    b = [_mk("2026-12-20", "WAS", 106, "BRK", 105)]
    r = compare_sources(a, b)
    assert r["finals_mismatches"] == [{"game": ["2026-12-20", "WAS", "BRK"],
                                       "side": "away", "espn_pts": 102, "br_pts": 106}]
    assert r["winner_mismatches"][0]["winner_espn"] == "BRK"
    assert r["winner_mismatches"][0]["winner_br"] == "WAS"
    assert r["finals_agreement_rate"] == 0.5


def test_agreement_quarter_mismatch_and_integrity():
    a = [_mk("2026-12-20", "WAS", 102, "BRK", 105, [33, 16, 26, 28], [28, 23, 28, 26])]
    b = [_mk("2026-12-20", "WAS", 102, "BRK", 105, [33, 16, 26, 27], [28, 23, 28, 26])]
    r = compare_sources(a, b)
    assert any(m.get("period") == 4 and m["side"] == "away" for m in r["quarter_mismatches"])
    # WAS quarters sum to 103 != 102 in source a -> internal integrity failure.
    assert r["internal_integrity_espn"]["checked"] == 1
    assert len(r["internal_integrity_espn"]["failures"]) == 1
    assert r["internal_integrity_br"]["failures"] == []


def test_agreement_coverage_gap():
    a = [_mk("2026-12-20", "WAS", 102, "BRK", 105)]
    b = [_mk("2026-12-20", "SAS", 109, "NOP", 96)]
    r = compare_sources(a, b)
    assert r["games_matched"] == 0
    assert r["games_only_in_espn"] == [["2026-12-20", "WAS", "BRK"]]
    assert r["games_only_in_br"] == [["2026-12-20", "SAS", "NOP"]]
    assert r["finals_agreement_rate"] is None


# ----------------------------------------------------------------- corpora

def test_corpus_integrity_espn():
    payload = _fixture_json("espn-finals-corpus*.json")
    games = games_from_corpus_json(payload, "espn-corpus")
    assert len(games) == 43
    keys = set()
    for g in games:
        assert g.key() not in keys, "duplicate key %r" % (g.key(),)
        keys.add(g.key())
        assert g.quarter_sum_ok(), "quarter sum != final for %r" % (g.key(),)
        assert g.date in ("2026-12-20", "2026-12-21", "2026-12-22",
                          "2026-12-23", "2026-12-25")
    assert sum(1 for g in games if g.status == "Final/OT") == 1
    # 42 games with 4 periods + 1 OT game with 5 periods per team.
    assert all(len(g.away_quarters) in (4, 5) for g in games)


def test_corpus_integrity_br():
    payload = _fixture_json("br-finals-corpus*.json")
    games = games_from_corpus_json(payload, "br-corpus")
    assert len(games) == 43
    for g in games:
        if g.away_quarters is not None:
            assert sum(g.away_quarters) == g.away_pts
            assert sum(g.home_quarters) == g.home_pts


# --------------------------------------------------------------- live_probe

def test_corpus_full_agreement_measured():
    """The headline number of the evidence pack, computed from the corpora."""
    espn = games_from_corpus_json(_fixture_json("espn-finals-corpus*.json"), "espn")
    br = games_from_corpus_json(_fixture_json("br-finals-corpus*.json"), "br")
    r = compare_sources(espn, br)
    assert r["games_matched"] == 43
    assert r["finals_compared"] == 86
    assert r["finals_mismatches"] == []
    assert r["finals_agreement_rate"] == 1.0
    assert r["winner_mismatches"] == []
    # BR quarter lines were captured corpus-wide only for 2026-12-22 (3 games).
    assert r["quarters_compared"] == 24
    assert r["quarter_mismatches"] == []
    assert r["internal_integrity_espn"]["checked"] == 43
    assert r["internal_integrity_espn"]["failures"] == []


def test_live_probe_filenames_stable_and_hashed():
    import live_probe
    assert live_probe.LIVE_PROBE_FILE == "live-probe__8ffc9bb59534.json"
    assert live_probe.LIVE_AGREEMENT_FILE == "live-agreement__aa11bb52f905.json"
    assert live_probe.LIVE_PROBE_FILE != live_probe.LIVE_AGREEMENT_FILE


def test_parse_br_raw_html_extracts_games():
    import live_probe
    html = """
    <div class="game_summary">
      <table class="teams">
        <tbody>
          <tr class="loser"><td class="right">&nbsp;</td>
              <td><a href="/teams/DAL/2027.html">Dallas</a></td>
              <td class="right">128</td></tr>
          <tr class="winner"><td class="right">o</td>
              <td><a href="/teams/GSW/2027.html">Golden State</a></td>
              <td class="right">118</td></tr>
        </tbody>
      </table>
    </div>
    """
    games = live_probe._parse_br_raw_html(html, "2026-12-22")
    assert len(games) == 1
    g = games[0]
    assert (g.away, g.away_pts, g.home, g.home_pts) == ("DAL", 128, "GSW", 118)
    assert g.source == "br-live-html"


def test_parse_br_raw_html_ignores_garbage():
    import live_probe
    assert live_probe._parse_br_raw_html("<html><body>nothing</body></html>",
                                         "2026-12-22") == []


def test_looks_like_markdown():
    import live_probe
    assert live_probe._looks_like_markdown("# NBA Games Played on December 22, 2026\n| [x](y) | 1 |")
    assert not live_probe._looks_like_markdown("<html><table></table></html>")


def test_is_raw_html():
    import live_probe
    assert live_probe._is_raw_html("<!DOCTYPE html><html><body>x</body></html>")
    assert live_probe._is_raw_html("junk <div class=\"game_summary\"> more")
    assert not live_probe._is_raw_html("# NBA Games Played on December 22, 2026\n\n| [x](y) | 1 |")


def test_parse_br_raw_html_generic_rows_fallback():
    import live_probe
    # No <table class="teams"> blocks: strategy 2 (generic team rows) applies.
    html = """
    <tr class="loser"><td class="right">&nbsp;</td>
      <td><a href="/teams/DAL/2027.html">Dallas</a></td>
      <td class="right">128</td></tr>
    <tr class="winner"><td class="right">o</td>
      <td><a href="/teams/GSW/2027.html">Golden State</a></td>
      <td class="right">118</td></tr>
    """
    games = live_probe._parse_br_raw_html(html, "2026-12-22")
    assert len(games) == 1
    g = games[0]
    assert (g.away, g.away_pts, g.home, g.home_pts) == ("DAL", 128, "GSW", 118)


def test_parse_br_raw_html_dedupes_repeated_blocks():
    import live_probe
    html = """
    <table class="teams">
      <tr class="loser"><td><a href="/teams/TOR/2027.html">Toronto</a></td>
          <td class="right">102</td></tr>
      <tr class="winner"><td><a href="/teams/WAS/2027.html">Washington</a></td>
          <td class="right">109</td></tr>
    </table>
    """ * 2
    games = live_probe._parse_br_raw_html(html, "2026-12-22")
    assert len(games) == 1
    assert (games[0].away, games[0].home) == ("TOR", "WAS")


def test_append_record_roundtrip(tmp_path):
    import live_probe
    path = tmp_path / "ev.json"
    live_probe._append_record(path, {"run_id": "r1", "x": 1}, "test")
    live_probe._append_record(path, {"run_id": "r2", "x": 2}, "test")
    doc = json.loads(path.read_text(encoding="utf-8"))
    assert doc["kind"] == "test"
    assert [r["run_id"] for r in doc["history"]] == ["r1", "r2"]
    assert doc["last_run"] == "r2"
