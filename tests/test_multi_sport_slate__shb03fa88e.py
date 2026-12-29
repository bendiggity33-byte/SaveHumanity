"""Tests for `savehumanity.multi_sport_slate__shb03fa88e` — multi-sport
coverage expansion (NHL, soccer, tennis, golf, MMA, cricket, boxing, rugby).

Layers:

* pure unit tests — the match-structure classifier, the evidence-backed
  MATCH_SERIES table, and the new config category mappings (no DB);
* invariant tests on the committed database (``data/savehumanity.db``),
  which is an immutable git fixture. They pin today's demo reality:
  five of the eight requested sports already have match-structured demo
  series; golf/MMA/boxing have zero markets. If a data refresh changes
  that, run ``python3 -m savehumanity.multi_sport_slate__shb03fa88e`` and
  commit the regenerated artifacts in the same change.
"""
from __future__ import annotations

import copy
import json
from pathlib import Path

from savehumanity.config import Config, categorize_series
from savehumanity.multi_sport_slate__shb03fa88e import (
    MATCH_SERIES, SPORT_CATEGORIES, audit, classify_event, payload_fingerprint,
)

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "savehumanity.db"
MD = ROOT / "reports" / "SPORTS_COVERAGE__shb03fa88e.md"
JSON = ROOT / "data" / "sports_coverage__shb03fa88e.json"

CFG = Config()


# ---------------------------------------------------------------------------
# classifier (pure)
# ---------------------------------------------------------------------------

class TestClassifyEvent:
    def test_two_way(self):
        out = classify_event(["Chicago wins", "Boston wins"])
        assert out == {"structure": "2way", "sides": ["Chicago", "Boston"]}

    def test_three_way_soccer_tie(self):
        out = classify_event(
            ["Tie is the result", "Genoa wins", "Bologna wins"])
        assert out == {"structure": "3way", "sides": ["Genoa", "Bologna"],
                       "tie_title": "Tie is the result"}

    def test_three_way_esports_tie_phrasing(self):
        out = classify_event(
            ["Game ends in a tie", "River Plate (Francesco) wins",
             "Flamengo (Andres) wins"])
        assert out is not None
        assert out["structure"] == "3way"
        assert out["tie_title"] == "Game ends in a tie"

    def test_rejects_totals_ladder(self):
        assert classify_event(
            ["Over 6.5 runs scored?", "Over 4.5 runs scored?"]) is None

    def test_rejects_prop_titles(self):
        assert classify_event(
            ["Vasily Podkolzin: 3+ goals", "Dylan Hryckowian: 2+ goals"]) is None

    def test_rejects_duplicate_sides(self):
        assert classify_event(["Chicago wins", "Chicago wins"]) is None

    def test_rejects_wrong_arity(self):
        assert classify_event(["Chicago wins"]) is None
        assert classify_event([]) is None
        # three titles but no tie market is not a 2-way match either
        assert classify_event(
            ["Chicago wins", "Boston wins", "Referee wins"]) is None

    def test_rejects_tie_with_wrong_count(self):
        # two tie-ish markets + one winner: malformed 3-way
        assert classify_event(
            ["Tie is the result", "Tie is the result", "Genoa wins"]) is None


# ---------------------------------------------------------------------------
# MATCH_SERIES evidence table + config mappings (pure)
# ---------------------------------------------------------------------------

class TestMatchSeriesTable:
    def test_requested_sports_present(self):
        sports = {m["sport"] for m in MATCH_SERIES.values()}
        for sport in ("NHL", "Soccer", "Tennis", "Cricket", "Rugby"):
            assert sport in sports, sport

    def test_structures_valid(self):
        for m in MATCH_SERIES.values():
            assert m["structure"] in ("2way", "3way")
            assert m["sport"] in SPORT_CATEGORIES

    def test_esports_deliberately_excluded(self):
        assert "KXESOCCERGAME" not in MATCH_SERIES
        assert categorize_series("KXESOCCERGAME", CFG) == "Esports"

    def test_subgame_series_excluded(self):
        for s in ("KXNHL1P", "KXNHL2P", "KXEPL1H", "KXNBA1Q", "KXITFSETWINNER",
                  "KXNHLTOTAL", "KXNHLGOAL"):
            assert s not in MATCH_SERIES

    def test_match_series_categories_agree(self):
        for s, m in MATCH_SERIES.items():
            assert categorize_series(s, CFG) == SPORT_CATEGORIES[m["sport"]], s


class TestConfigMappings:
    def test_sixth_wave_prefixes(self):
        assert categorize_series("KXPREMMATCH", CFG) == "Rugby"
        assert categorize_series("KXWODIMATCH", CFG) == "Cricket"
        assert categorize_series("KXSIXKINGSMATCH", CFG) == "Tennis"
        assert categorize_series("KXNBBGAME", CFG) == "Intl Basketball"
        assert categorize_series("KXSLBSPREAD", CFG) == "Intl Basketball"
        assert categorize_series("KXMYSLTOTAL", CFG) == "Soccer"
        assert categorize_series("KXABLGAME", CFG) == "Baseball"

    def test_existing_sports_unchanged(self):
        assert categorize_series("KXNHLGAME", CFG) == "NHL"
        assert categorize_series("KXSERIEAGAME", CFG) == "Soccer"
        assert categorize_series("KXITFMATCH", CFG) == "Tennis"
        assert categorize_series("KXT20MATCH", CFG) == "Cricket"
        assert categorize_series("KXNBAGAME", CFG) == "NBA"

    def test_token_catch_for_gap_sports(self):
        assert categorize_series("KXUFC-26DEC28XXXYYY", CFG) == "MMA"
        assert categorize_series("KXPGA-26DEC29LEAD", CFG) == "Golf"
        assert categorize_series("KXBOXING-26DEC30MAIN", CFG) == "Boxing"
        assert categorize_series("KXRUGBY-27JAN02WRC", CFG) == "Rugby"
        assert categorize_series("KXATP-26DEC28FINAL", CFG) == "Tennis"
        assert categorize_series("KXCRICKET-27JAN03T20", CFG) == "Cricket"

    def test_token_substring_safety(self):
        # "WTA" is a SUBSTRING of KXLOWTATL but not a '-'-token; the
        # min-temperature series must stay Weather (regression guard).
        assert categorize_series("KXLOWTATL", CFG) == "Weather"
        # BOXOFFICE keeps Culture priority (sports group appended last).
        assert categorize_series("KXBOXOFFICE-26DEC28HOME", CFG) == "Culture"


# ---------------------------------------------------------------------------
# fingerprint (pure)
# ---------------------------------------------------------------------------

class TestFingerprint:
    def test_ignores_wallclock(self):
        base = {"a": 1, "b": [1, 2, {"c": "x"}],
                "ran_at_epoch": 123.0, "ran_at_iso": "2026-01-01T00:00:00Z"}
        other = copy.deepcopy(base)
        other["ran_at_epoch"] = 999.0
        other["ran_at_iso"] = "2026-12-31T23:59:59Z"
        assert payload_fingerprint(base) == payload_fingerprint(other)

    def test_sensitive_to_content(self):
        a = {"sports": {"NHL": {"markets": 1}}}
        b = {"sports": {"NHL": {"markets": 2}}}
        assert payload_fingerprint(a) != payload_fingerprint(b)


# ---------------------------------------------------------------------------
# committed-DB invariants
# ---------------------------------------------------------------------------

class CommittedDatabaseInvariants:
    def setup_method(self):
        if not DB.exists():
            self.skipTest("canonical DB not present")
        self.payload = audit(DB)

    def test_committed_artifacts_match_recompute(self):
        committed = json.loads(JSON.read_text(encoding="utf-8"))
        assert committed["payload_sha256"] == self.payload["payload_sha256"], \
            "DB or code drift — run `python3 -m " \
            "savehumanity.multi_sport_slate__shb03fa88e` and commit the " \
            "refreshed artifacts in the same change."

    def test_md_matches_recompute(self):
        from savehumanity.multi_sport_slate__shb03fa88e import render_markdown
        assert MD.read_text(encoding="utf-8") == render_markdown(self.payload), \
            "Markdown drift — regenerate artifacts in the same change."

    def test_sports_with_demo_series_have_markets(self):
        for sport in ("NHL", "Soccer", "Tennis", "Cricket", "Rugby"):
            s = self.payload["sports"][sport]
            assert s["has_markets"], f"{sport} unexpectedly empty"
            assert s["markets"] > 0
            assert s["events"] > 0

    def test_match_series_events_classify_clean(self):
        """Every match-structured event in the committed DB must classify —
        a failure means a new wire shape arrived and the classifier (not
        the slate) must be extended before any slate work."""
        total_bad = 0
        for sport, s in self.payload["sports"].items():
            for series, m in s["match_series"].items():
                total_bad += m["events_unclassified"]
        assert total_bad == 0, \
            f"{total_bad} match events failed classification — extend " \
            "classify_event for the new wire shape first"

    def test_soccer_counts_exclude_esports(self):
        # KXESOCCERGAME (1,998 markets) is Esports; Soccer's own numbers
        # must come from real soccer series only.
        soccer = self.payload["sports"]["Soccer"]
        assert soccer["series_list"] == sorted(soccer["series_list"])
        assert soccer["markets"] < self.payload["counts"]["markets"]
        assert categorize_series("KXESOCCERGAME", CFG) == "Esports"


class TestGolfMmaBoxingStillGaps(CommittedDatabaseInvariants):
    """Pins today's demo reality: golf/MMA/boxing have ZERO markets.

    When Kalshi demo lists them (or a refresh ingests them), these fail on
    purpose: regenerate the artifacts, extend MATCH_SERIES with the new
    series (title evidence), and update this pin.
    """

    def test_gap_sports_have_zero_markets(self):
        gaps = []
        for sport in ("Golf", "MMA", "Boxing"):
            s = self.payload["sports"][sport]
            assert s["has_markets"] is False or s["markets"] == 0, \
                (f"{sport} now has {s['markets']} demo markets — regenerate "
                 f"artifacts, extend MATCH_SERIES with title evidence, and "
                 f"update this pin")
            if s["markets"] == 0:
                gaps.append(sport)
        assert set(gaps) == {"Golf", "MMA", "Boxing"}
